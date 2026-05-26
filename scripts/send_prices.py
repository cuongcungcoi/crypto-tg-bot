import html
from datetime import datetime, timezone

import requests

from telegram import send

URL = "https://api.coingecko.com/api/v3/coins/markets"
PARAMS = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 20,
    "page": 1,
    "price_change_percentage": "24h",
}
TOP_N = 20


def fetch():
    r = requests.get(URL, params=PARAMS, timeout=30, headers={"User-Agent": "crypto-tg-bot/1.0"})
    r.raise_for_status()
    return r.json()


def fmt_price(p: float) -> str:
    if p is None:
        return "n/a"
    if p >= 1000:
        return f"${p:,.0f}"
    if p >= 1:
        return f"${p:,.2f}"
    if p >= 0.01:
        return f"${p:,.4f}"
    return f"${p:.6f}"


def fmt_change(c: float) -> str:
    if c is None:
        return "    n/a"
    sign = "+" if c >= 0 else ""
    return f"{sign}{c:.2f}%"


def format_message(coins) -> str:
    today = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    header = f"Crypto Prices — {today}\nTop 20 by market cap\n"
    rows = [f"{'#':>2}  {'Coin':<12} {'Price':>12}  {'24h':>8}"]
    rows.append("-" * 40)
    for i, c in enumerate(coins[:TOP_N], 1):
        symbol = (c.get("symbol") or "").upper()
        price = fmt_price(c.get("current_price"))
        change = fmt_change(c.get("price_change_percentage_24h"))
        rows.append(f"{i:>2}  {symbol:<12} {price:>12}  {change:>8}")
    table = "\n".join(rows)
    return f"<b>{html.escape(header.strip())}</b>\n<pre>{html.escape(table)}</pre>"


def main() -> None:
    coins = fetch()
    send(format_message(coins))


if __name__ == "__main__":
    main()
