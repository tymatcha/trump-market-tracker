import os
from dotenv import load_dotenv

load_dotenv()


def _bool(key: str, default: bool = True) -> bool:
    return os.getenv(key, str(default)).lower() in ("true", "1", "yes")


def _int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


# ─── Required ─────────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID: str = os.getenv("TELEGRAM_CHAT_ID", "")

# ─── Optional ─────────────────────────────────────────────────────────────────
NEWSAPI_KEY: str = os.getenv("NEWSAPI_KEY", "")
TWITTER_USERNAME: str = os.getenv("TWITTER_USERNAME", "")
TWITTER_PASSWORD: str = os.getenv("TWITTER_PASSWORD", "")
TWITTER_EMAIL: str = os.getenv("TWITTER_EMAIL", "")

# ─── Source Toggles ──────────────────────────────────────────────────────────
ENABLE_TRUTH_SOCIAL: bool = _bool("ENABLE_TRUTH_SOCIAL", True)
ENABLE_TWITTER: bool = _bool("ENABLE_TWITTER", False)
ENABLE_NEWS: bool = _bool("ENABLE_NEWS", True)
ENABLE_WHITEHOUSE: bool = _bool("ENABLE_WHITEHOUSE", True)

# ─── Tuning ───────────────────────────────────────────────────────────────────
POLL_INTERVAL_MINUTES: int = _int("POLL_INTERVAL_MINUTES", 5)
MIN_CONFIDENCE: int = _int("MIN_CONFIDENCE", 7)


def validate() -> list[str]:
    """Return list of missing required config keys."""
    missing = []
    if not ANTHROPIC_API_KEY:
        missing.append("ANTHROPIC_API_KEY")
    if not TELEGRAM_BOT_TOKEN:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not TELEGRAM_CHAT_ID:
        missing.append("TELEGRAM_CHAT_ID")
    return missing
