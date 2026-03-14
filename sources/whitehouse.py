import feedparser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from .base import BaseSource, Item

RSS_FEEDS = [
    "https://www.whitehouse.gov/news/feed/",
    "https://www.whitehouse.gov/presidential-actions/feed/",
]


class WhiteHouseSource(BaseSource):
    name = "whitehouse"

    def fetch(self) -> list[Item]:
        items: list[Item] = []
        seen: set[str] = set()

        for feed_url in RSS_FEEDS:
            try:
                feed = feedparser.parse(feed_url)
            except Exception as e:
                print(f"[whitehouse] fetch error for {feed_url}: {e}")
                continue

            for entry in feed.entries:
                url = entry.get("link", "")
                if url in seen:
                    continue
                seen.add(url)

                title = entry.get("title", "").strip()
                content = entry.get("summary", entry.get("description", "")).strip()
                if not content:
                    content = title

                try:
                    pub = parsedate_to_datetime(entry.get("published", ""))
                    pub = pub.astimezone(timezone.utc)
                except Exception:
                    pub = datetime.now(timezone.utc)

                items.append(Item(
                    id=Item.make_id(url or title),
                    source=self.name,
                    title=title[:200],
                    content=content[:2000],
                    url=url,
                    published_at=pub,
                ))

        return items
