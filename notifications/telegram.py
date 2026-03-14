"""
Telegram notification sender.

Uses python-telegram-bot's synchronous Bot.send_message wrapper.
"""

import asyncio
from datetime import datetime, timezone

import config
from analysis.claude import MarketSignal
from sources.base import Item

_SOURCE_LABELS = {
    "truth_social": "Truth Social",
    "twitter":      "X / Twitter",
    "news":         "News",
    "whitehouse":   "White House",
}

_DIRECTION_EMOJI = {
    "BULLISH": "🟢",
    "BEARISH": "🔴",
    "NEUTRAL": "⚪",
}

_RECOMMENDATION = {
    "BULLISH": "Consider LONG BTC 📈",
    "BEARISH": "Consider SHORT BTC 📉",
    "NEUTRAL": "Hold / No action ➡️",
}


def _build_message(item: Item, signal: MarketSignal) -> str:
    emoji = _DIRECTION_EMOJI.get(signal.direction, "⚪")
    source_label = _SOURCE_LABELS.get(item.source, item.source.replace("_", " ").title())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # Truncate post content for display
    preview = item.content[:280].replace("<", "&lt;").replace(">", "&gt;")
    if len(item.content) > 280:
        preview += "…"

    lines = [
        f"{emoji} *{signal.direction} SIGNAL — Bitcoin*",
        "",
        f"📰 *Source:* {source_label}",
        f"📌 *Trump:* _{preview}_",
        "",
        f"🧠 *Analysis:* {signal.reasoning}",
        f"⚡ *Key Factor:* {signal.key_factor}",
        "",
        f"📊 *Confidence:* {signal.confidence}/10",
        f"💡 *Recommendation:* {_RECOMMENDATION[signal.direction]}",
    ]

    if item.url:
        lines += ["", f"🔗 {item.url}"]

    lines += ["", f"⏰ {now}"]
    return "\n".join(lines)


async def _send_async(text: str) -> None:
    from telegram import Bot
    from telegram.constants import ParseMode

    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
    await bot.send_message(
        chat_id=config.TELEGRAM_CHAT_ID,
        text=text,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


def send(item: Item, signal: MarketSignal) -> None:
    """Send a market signal notification to Telegram."""
    if not (config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID):
        print("[telegram] Missing bot token or chat ID — skipping notification")
        return

    text = _build_message(item, signal)
    try:
        asyncio.run(_send_async(text))
    except Exception as e:
        print(f"[telegram] Send error: {e}")


def send_test() -> None:
    """Send a test message to verify Telegram is configured correctly."""
    from sources.base import Item
    from analysis.claude import MarketSignal
    from datetime import timezone

    dummy_item = Item(
        id="test",
        source="truth_social",
        title="Test signal from Trump Market Tracker",
        content="This is a test notification to confirm your Telegram bot is working correctly. "
                "The tracker is online and monitoring Trump's activity.",
        url="https://truthsocial.com/@realDonaldTrump",
        published_at=datetime.now(timezone.utc),
    )
    dummy_signal = MarketSignal(
        direction="BULLISH",
        confidence=8,
        reasoning="This is a test message. In real usage, Claude will analyze each Trump post "
                  "and provide a genuine market assessment.",
        key_factor="Test signal — tracker is online",
    )
    send(dummy_item, dummy_signal)
    print("[telegram] Test message sent!")
