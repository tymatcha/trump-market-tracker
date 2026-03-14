#!/usr/bin/env python3
"""
Trump Market Tracker
────────────────────
Monitors Trump's activity across Truth Social, X/Twitter, news outlets,
and the White House RSS feed. Uses Claude AI to assess Bitcoin market impact
and sends Telegram alerts for high-confidence signals.
"""

import sys
import time
from datetime import datetime, timezone

import schedule
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

import config
import storage.db as db
from analysis.claude import analyze
from notifications.telegram import send
from sources.base import BaseSource

console = Console()


# ─── Source Registry ──────────────────────────────────────────────────────────

def build_sources() -> list[BaseSource]:
    sources: list[BaseSource] = []

    if config.ENABLE_TRUTH_SOCIAL:
        from sources.truth_social import TruthSocialSource
        sources.append(TruthSocialSource())

    if config.ENABLE_NEWS:
        from sources.news import NewsSource
        sources.append(NewsSource())

    if config.ENABLE_WHITEHOUSE:
        from sources.whitehouse import WhiteHouseSource
        sources.append(WhiteHouseSource())

    if config.ENABLE_TWITTER:
        from sources.twitter import TwitterSource
        sources.append(TwitterSource())

    return sources


# ─── Polling Logic ────────────────────────────────────────────────────────────

def poll(sources: list[BaseSource]) -> None:
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
    console.print(f"\n[dim]── Poll at {ts} ──────────────────────────────[/dim]")

    for source in sources:
        try:
            items = source.fetch()
        except Exception as e:
            console.print(f"[red][{source.name}] fetch failed: {e}[/red]")
            continue

        # Bootstrap: on first run, mark all existing items as seen without analyzing
        if not db.is_bootstrapped(source.name):
            console.print(
                f"[yellow][{source.name}] Bootstrap — marking {len(items)} existing items as seen (no alerts)[/yellow]"
            )
            for item in items:
                db.mark_processed(item.id, item.source, item.title)
            db.set_bootstrapped(source.name)
            continue

        new_count = 0
        for item in items:
            if db.is_processed(item.id):
                continue

            new_count += 1
            console.print(f"[cyan][{source.name}][/cyan] New: {item.title[:80]}")

            signal = analyze(item)
            db.mark_processed(item.id, item.source, item.title, signal.direction, signal.confidence)

            direction_color = {"BULLISH": "green", "BEARISH": "red", "NEUTRAL": "dim"}.get(
                signal.direction, "dim"
            )
            console.print(
                f"  [{direction_color}]{signal.direction}[/{direction_color}] "
                f"confidence={signal.confidence}/10 | {signal.key_factor}"
            )

            if signal.confidence >= config.MIN_CONFIDENCE and signal.direction != "NEUTRAL":
                console.print(f"  [bold yellow]→ Sending Telegram alert![/bold yellow]")
                send(item, signal)

        if new_count == 0:
            console.print(f"[dim][{source.name}] No new items[/dim]")


# ─── Startup Banner ───────────────────────────────────────────────────────────

def print_banner(sources: list[BaseSource]) -> None:
    console.print(Panel.fit(
        "[bold white]🇺🇸 Trump Market Tracker[/bold white]\n"
        "[dim]AI-powered Bitcoin signal from Trump's activity[/dim]",
        border_style="blue",
    ))

    table = Table(box=box.SIMPLE, show_header=True, header_style="bold cyan")
    table.add_column("Source", style="white")
    table.add_column("Status", style="green")
    table.add_column("Details")

    source_names = {s.name for s in sources}

    rows = [
        ("Truth Social", "truth_social", "RSS: truthsocial.com/@realDonaldTrump.rss"),
        ("X / Twitter",  "twitter",      "twscrape (requires account creds)"),
        ("News",         "news",         "Reuters + AP RSS + NewsAPI.org"),
        ("White House",  "whitehouse",   "whitehouse.gov RSS feeds"),
    ]
    for label, key, detail in rows:
        enabled = key in source_names
        table.add_row(
            label,
            "✅ ON" if enabled else "⏸ OFF",
            detail if enabled else "[dim]disabled in .env[/dim]",
        )

    console.print(table)
    console.print(
        f"[bold]Poll interval:[/bold] every {config.POLL_INTERVAL_MINUTES} min  |  "
        f"[bold]Min confidence:[/bold] {config.MIN_CONFIDENCE}/10  |  "
        f"[bold]Market:[/bold] Bitcoin (BTC)\n"
    )


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main() -> None:
    # Validate config
    missing = config.validate()
    if missing:
        console.print(f"[red bold]Missing required config:[/red bold] {', '.join(missing)}")
        console.print("[yellow]Copy .env.example → .env and fill in the required values.[/yellow]")
        sys.exit(1)

    # Init database
    db.init()

    # Build enabled sources
    sources = build_sources()
    if not sources:
        console.print("[red]No sources enabled. Check ENABLE_* settings in .env[/red]")
        sys.exit(1)

    print_banner(sources)

    # First poll immediately
    poll(sources)

    # Schedule recurring polls
    schedule.every(config.POLL_INTERVAL_MINUTES).minutes.do(poll, sources=sources)
    console.print(f"[green]Scheduler running — next poll in {config.POLL_INTERVAL_MINUTES} minute(s).[/green]")
    console.print("[dim]Press Ctrl+C to stop.[/dim]\n")

    try:
        while True:
            schedule.run_pending()
            time.sleep(15)
    except KeyboardInterrupt:
        console.print("\n[yellow]Stopped.[/yellow]")


if __name__ == "__main__":
    main()
