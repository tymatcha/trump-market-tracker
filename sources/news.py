import feedparser
import requests
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import config
from .base import BaseSource, Item

# RSS feeds from major outlets — free, no key needed
RSS_FEEDS = [
    ("reuters",  "https://feeds.reuters.com/reuters/topNews"),
    ("ap_news",  "https://rsshub.app/ap/topics/apf-topnews"),
    ("politico", "https://rss.politico.com/politics-news.xml"),
]

NEWSAPI_URL = "https://newsapi.org/v2/everything"
TRUMP_KEYWORDS = {"trump", "donald trump", "president trump", "white house", "executive order"}


def _mentions_trump(text: str) -> bool:
    low = text.lower()
    return any(kw in low for kw in TRUMP_KEYWORDS)


class NewsSource(BaseSource):
    name = "news"

    def _fetch_rss(self) -> list[Item]:
        items: list[Item] = []
        seen: set[str] = set()

        for outlet, feed_url in RSS_FEEDS:
            try:
                feed = feedparser.parse(feed_url)
            except Exception as e:
                print(f"[news/{outlet}] fetch error: {e}")
                continue

            for entry in feed.entries:
                url = entry.get("link", "")
                if url in seen:
                    continue
                seen.add(url)

                title = entry.get("title", "").strip()
                content = entry.get("summary", entry.get("description", "")).strip()
                combined = f"{title} {content}"

                if not _mentions_trump(combined):
                    continue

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

    def _fetch_newsapi(self) -> list[Item]:
        if not config.NEWSAPI_KEY:
            return []

        try:
            resp = requests.get(
                NEWSAPI_URL,
                params={
                    "q": "Trump",
                    "language": "en",
                    "sortBy": "publishedAt",
                    "pageSize": 20,
                },
                headers={"X-Api-Key": config.NEWSAPI_KEY},
                timeout=10,
            )
            resp.raise_for_status()
            articles = resp.json().get("articles", [])
        except Exception as e:
            print(f"[news/newsapi] fetch error: {e}")
            return []

        items: list[Item] = []
        for art in articles:
            url = art.get("url", "")
            title = art.get("title", "").strip()
            content = art.get("description", "").strip() or art.get("content", "").strip()

            try:
                pub = datetime.fromisoformat(art.get("publishedAt", "").rstrip("Z"))
                pub = pub.replace(tzinfo=timezone.utc)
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

    def fetch(self) -> list[Item]:
        rss_items = self._fetch_rss()
        api_items = self._fetch_newsapi()

        # Merge, deduplicate by id
        seen: set[str] = set()
        merged: list[Item] = []
        for item in rss_items + api_items:
            if item.id not in seen:
                seen.add(item.id)
                merged.append(item)

        return merged
