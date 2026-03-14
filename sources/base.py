import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Item:
    id: str               # SHA256 of url or post id — used as dedup key
    source: str           # "truth_social" | "twitter" | "news" | "whitehouse"
    title: str            # headline or first line of post
    content: str          # full text / description
    url: str
    published_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @staticmethod
    def make_id(value: str) -> str:
        return hashlib.sha256(value.encode()).hexdigest()


class BaseSource(ABC):
    name: str = "unknown"

    @abstractmethod
    def fetch(self) -> list[Item]:
        """Return new items from this source (newest first)."""
        ...
