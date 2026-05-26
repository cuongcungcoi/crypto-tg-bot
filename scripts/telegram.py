import os
import sys
import requests

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
API = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

MAX_LEN = 4096


def send(text: str, parse_mode: str = "HTML", disable_preview: bool = True) -> None:
    chunks = [text[i : i + MAX_LEN] for i in range(0, len(text), MAX_LEN)] or [""]
    for chunk in chunks:
        r = requests.post(
            API,
            json={
                "chat_id": CHAT_ID,
                "text": chunk,
                "parse_mode": parse_mode,
                "disable_web_page_preview": disable_preview,
            },
            timeout=30,
        )
        if not r.ok:
            print(f"Telegram error {r.status_code}: {r.text}", file=sys.stderr)
            r.raise_for_status()
