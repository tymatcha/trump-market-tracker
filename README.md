# 🇺🇸 Trump Market Tracker

An AI-powered bot that monitors Donald Trump's public activity and sends **Telegram alerts** on whether to **BUY or SHORT Bitcoin** based on his posts, statements, and official actions.

---

## How It Works

1. **Monitors** Trump's activity every 5 minutes across multiple sources
2. **Analyzes** each new post using Claude AI to assess Bitcoin market impact
3. **Alerts** you on Telegram when a high-confidence signal is detected

---

## Sources Monitored

| Source | Method | Cost |
|--------|--------|------|
| Truth Social (`@realDonaldTrump`) | Mastodon API | Free |
| White House (`whitehouse.gov`) | RSS Feed | Free |
| Reuters / AP News | RSS Feed | Free |
| X / Twitter (`@realDonaldTrump`) | twscrape (optional) | Free |
| NewsAPI.org | REST API (optional) | Free tier |

---

## Example Telegram Alert

```
🔴 BEARISH SIGNAL — Bitcoin

📰 Source: Truth Social
📌 Trump: "We are announcing new 25% tariffs on all imports from..."

🧠 Analysis: New tariffs increase trade war risk and dampen risk appetite.
   Crypto markets typically sell off on escalating trade tensions.
⚡ Key Factor: Trade war escalation → risk-off sentiment

📊 Confidence: 8/10
💡 Recommendation: Consider SHORT BTC 📉

🔗 https://truthsocial.com/@realDonaldTrump/...
⏰ 2026-03-15 14:32 UTC
```

---

## Setup

### 1. Clone & Install

```bash
git clone https://github.com/tymatcha/trump-market-tracker.git
cd trump-market-tracker
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```env
ANTHROPIC_API_KEY=...     # console.anthropic.com
TELEGRAM_BOT_TOKEN=...    # from @BotFather on Telegram
TELEGRAM_CHAT_ID=...      # your Telegram chat ID (see below)
```

### 3. Get Your Telegram Chat ID

1. Message [@BotFather](https://t.me/BotFather) → `/newbot` → follow prompts → copy the token
2. Open your new bot on Telegram and send it any message
3. Visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
4. Find `"chat": {"id": 123456789}` — that number is your `TELEGRAM_CHAT_ID`

### 4. Test Telegram

```bash
python -c "from notifications.telegram import send_test; send_test()"
```

### 5. Run

```bash
python main.py
```

---

## Configuration Options (`.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | required | Claude API key |
| `TELEGRAM_BOT_TOKEN` | required | Telegram bot token |
| `TELEGRAM_CHAT_ID` | required | Your Telegram chat ID |
| `NEWSAPI_KEY` | optional | newsapi.org key (free tier: 100 req/day) |
| `TWITTER_USERNAME` | optional | Throwaway account for X/Twitter scraping |
| `TWITTER_PASSWORD` | optional | |
| `TWITTER_EMAIL` | optional | |
| `ENABLE_TRUTH_SOCIAL` | `true` | Toggle Truth Social source |
| `ENABLE_TWITTER` | `false` | Toggle Twitter/X source |
| `ENABLE_NEWS` | `true` | Toggle news RSS source |
| `ENABLE_WHITEHOUSE` | `true` | Toggle White House RSS source |
| `POLL_INTERVAL_MINUTES` | `5` | How often to check for new posts |
| `MIN_CONFIDENCE` | `7` | Minimum score (1–10) to send an alert |

---

## Running 24/7

To keep the tracker running after closing your terminal:

```bash
nohup python main.py > tracker.log 2>&1 &
```

Check logs:
```bash
tail -f tracker.log
```

Stop it:
```bash
pkill -f main.py
```

For always-on monitoring, deploy to a cheap cloud VM (~$4–6/month on DigitalOcean or Vultr).

---

## Project Structure

```
trump-market-tracker/
├── main.py                  # Entry point + polling loop
├── config.py                # Loads settings from .env
├── sources/
│   ├── truth_social.py      # Truth Social via Mastodon API
│   ├── whitehouse.py        # White House RSS
│   ├── news.py              # Reuters/AP RSS + NewsAPI
│   └── twitter.py           # X/Twitter via twscrape (optional)
├── analysis/
│   └── claude.py            # Claude AI market analysis
├── notifications/
│   └── telegram.py          # Telegram alerts
├── storage/
│   └── db.py                # SQLite deduplication
└── .env.example             # Config template
```

---

## Cost

| Service | Cost |
|---------|------|
| Claude API | ~$1–5/month |
| Telegram | Free |
| All data sources (default) | Free |

---

## Disclaimer

This tool is for informational purposes only and does not constitute financial advice. Always do your own research before making trading decisions.
