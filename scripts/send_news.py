from __future__ import annotations

import html
from datetime import datetime, timedelta, timezone

import feedparser

from telegram import send

FEEDS = [
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
    ("CoinTelegraph", "https://cointelegraph.com/rss"),
    ("Decrypt", "https://decrypt.co/feed"),
    ("The Block", "https://www.theblock.co/rss.xml"),
    ("Bitcoin Magazine", "https://bitcoinmagazine.com/.rss/full/"),
]

LOOKBACK = timedelta(hours=24)
TOP_N = 5


def parse_time(entry) -> datetime | None:
    for key in ("published_parsed", "updated_parsed"):
        t = entry.get(key)
        if t:
            return datetime(*t[:6], tzinfo=timezone.utc)
    return None


def fetch_all():
    cutoff = datetime.now(timezone.utc) - LOOKBACK
    items = []
    seen_titles = set()
    for source, url in FEEDS:
        try:
            feed = feedparser.parse(url)
        except Exception as e:
            print(f"[warn] failed to fetch {source}: {e}")
            continue
        for entry in feed.entries:
            published = parse_time(entry)
            if not published or published < cutoff:
                continue
            title = (entry.get("title") or "").strip()
            link = (entry.get("link") or "").strip()
            if not title or not link:
                continue
            key = title.lower()
            if key in seen_titles:
                continue
            seen_titles.add(key)
            items.append({"source": source, "title": title, "link": link, "published": published})
    items.sort(key=lambda x: x["published"], reverse=True)
    return items


def format_message(items) -> str:
    today = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    lines = [f"<b>Crypto News — {today}</b>", "Top 5 stories in the last 24h", ""]
    for i, it in enumerate(items[:TOP_N], 1):
        title = html.escape(it["title"])
        link = html.escape(it["link"], quote=True)
        source = html.escape(it["source"])
        lines.append(f'{i}. <a href="{link}">{title}</a>')
        lines.append(f"   <i>{source}</i>")
        lines.append("")
    return "\n".join(lines).rstrip()


def main() -> None:
    items = fetch_all()
    if not items:
        send("<b>Crypto News</b>\nNo fresh stories found in the last 24h.")
        return
    send(format_message(items))


if __name__ == "__main__":
    main()
