"""
Twitter/X source using twscrape (unofficial scraper).

Requires a throwaway Twitter account. Set in .env:
  TWITTER_USERNAME=...
  TWITTER_PASSWORD=...
  TWITTER_EMAIL=...

If credentials are missing, this source is silently disabled.
"""

import asyncio
from datetime import timezone

import config
from .base import BaseSource, Item

TRUMP_USER_ID = 25073877  # @realDonaldTrump numeric user ID


class TwitterSource(BaseSource):
    name = "twitter"
    _api = None
    _ready = False

    def _setup(self) -> bool:
        if not (config.TWITTER_USERNAME and config.TWITTER_PASSWORD):
            return False
        try:
            from twscrape import API as TwAPI  # type: ignore
            self._api = TwAPI()

            async def _add_account():
                await self._api.pool.add_account(
                    config.TWITTER_USERNAME,
                    config.TWITTER_PASSWORD,
                    config.TWITTER_EMAIL or config.TWITTER_USERNAME,
                    config.TWITTER_PASSWORD,
                )
                await self._api.pool.login_all()

            asyncio.get_event_loop().run_until_complete(_add_account())
            self._ready = True
            return True
        except Exception as e:
            print(f"[twitter] setup error: {e}")
            return False

    def fetch(self) -> list[Item]:
        if not self._ready and not self._setup():
            return []

        async def _get_tweets():
            items: list[Item] = []
            try:
                async for tweet in self._api.user_tweets(TRUMP_USER_ID, limit=20):
                    pub = tweet.date.astimezone(timezone.utc)
                    items.append(Item(
                        id=Item.make_id(str(tweet.id)),
                        source=self.name,
                        title=tweet.rawContent[:200],
                        content=tweet.rawContent[:2000],
                        url=f"https://x.com/realDonaldTrump/status/{tweet.id}",
                        published_at=pub,
                    ))
            except Exception as e:
                print(f"[twitter] fetch error: {e}")
            return items

        try:
            return asyncio.get_event_loop().run_until_complete(_get_tweets())
        except RuntimeError:
            return asyncio.run(_get_tweets())
