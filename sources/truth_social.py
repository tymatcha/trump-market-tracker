"""
Truth Social source using the Mastodon-compatible REST API.

No authentication required for public timelines.
"""

import re
import requests
from datetime import datetime, timezone

from .base import BaseSource, Item

TRUMP_ACCOUNT_ID = "107780257626128497"
API_URL = f"https://truthsocial.com/api/v1/accounts/{TRUMP_ACCOUNT_ID}/statuses"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )
}


def _strip_html(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
    return re.sub(r"\s+", " ", text).strip()


class TruthSocialSource(BaseSource):
    name = "truth_social"

    def fetch(self) -> list[Item]:
        try:
            resp = requests.get(
                API_URL,
                params={"limit": 20, "exclude_replies": "false"},
                headers=HEADERS,
                timeout=15,
            )
            resp.raise_for_status()
            posts = resp.json()
        except Exception as e:
            print(f"[truth_social] fetch error: {e}")
            return []

        items: list[Item] = []
        for post in posts:
            post_id = post.get("id", "")
            raw_content = post.get("content", "")

            # For reblogs, use the original post's content
            if post.get("reblog"):
                reblog = post["reblog"]
                raw_content = reblog.get("content", raw_content)
                post_id = reblog.get("id", post_id)

            content = _strip_html(raw_content)
            if not content:
                continue

            url = post.get("url", f"https://truthsocial.com/@realDonaldTrump/{post_id}")

            try:
                pub = datetime.fromisoformat(post["created_at"].rstrip("Z")).replace(tzinfo=timezone.utc)
            except Exception:
                pub = datetime.now(timezone.utc)

            items.append(Item(
                id=Item.make_id(post_id),
                source=self.name,
                title=content[:200],
                content=content[:2000],
                url=url,
                published_at=pub,
            ))

        return items
