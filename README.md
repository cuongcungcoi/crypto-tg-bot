# crypto-tg-bot

Free Telegram bot chạy trên GitHub Actions:
- **09:00 VN** — gửi 5 tin crypto hot nhất 24h qua (RSS từ CoinDesk, CoinTelegraph, Decrypt, The Block, Bitcoin Magazine).
- **10:00 VN** — gửi giá 20 coin top theo market cap (CoinGecko public API).

Không tốn tiền: GitHub Actions free tier (2000 phút/tháng cho repo private, unlimited cho repo public) + API miễn phí không cần key.

## Setup

### 1. Tạo Telegram bot

1. Mở Telegram, chat với [@BotFather](https://t.me/BotFather).
2. Gõ `/newbot`, đặt tên + username (phải kết thúc bằng `bot`, ví dụ `my_crypto_news_bot`).
3. BotFather trả về **bot token** dạng `123456789:ABC-DEF...`. Lưu lại.

### 2. Lấy chat ID

1. Mở chat với bot vừa tạo, nhấn **Start** (hoặc gửi `/start`).
2. Mở browser: `https://api.telegram.org/bot<TOKEN>/getUpdates` (thay `<TOKEN>` bằng token bước 1).
3. Tìm trường `"chat":{"id":<số>,...}` — số đó là **chat ID** của mày.

> Muốn gửi vào group? Thêm bot vào group, gửi 1 tin trong group, rồi check `getUpdates` lại. Group chat ID âm (vd `-1001234567890`).

### 3. Push lên GitHub

```bash
cd ~/crypto-tg-bot
git init
git add .
git commit -m "Initial crypto telegram bot"
gh repo create crypto-tg-bot --public --source=. --push
```

(Cần `gh` CLI và đã login. Hoặc tự tạo repo trên github.com rồi `git remote add origin ... && git push -u origin main`.)

### 4. Set secrets trong repo

```bash
gh secret set TELEGRAM_BOT_TOKEN
gh secret set TELEGRAM_CHAT_ID
```

Hoặc UI: GitHub repo → Settings → Secrets and variables → Actions → New repository secret.

### 5. Test ngay

Trigger thủ công workflow (không cần đợi 9h sáng):

```bash
gh workflow run "Daily Crypto News"
gh workflow run "Daily Top 20 Prices"
```

Hoặc tab **Actions** trên GitHub → chọn workflow → **Run workflow**.

## Cấu trúc

```
scripts/
  telegram.py      # helper gửi message
  send_news.py     # fetch RSS, lọc 24h, top 5
  send_prices.py   # fetch CoinGecko, top 20
.github/workflows/
  news.yml         # cron 02:00 UTC = 09:00 VN
  prices.yml       # cron 03:00 UTC = 10:00 VN
```

## Test local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN=...
export TELEGRAM_CHAT_ID=...
python scripts/send_news.py
python scripts/send_prices.py
```

## Lưu ý

- GitHub Actions cron là **best-effort** — có thể trễ 5-30 phút vào giờ peak. Bình thường cho daily bot.
- CoinGecko free tier: 10-30 req/phút. Bot này chỉ 2 req/ngày nên không lo.
- Muốn đổi giờ: sửa `cron` trong 2 file `.github/workflows/*.yml`. Cron syntax là UTC.
- Muốn thêm/bớt feed: sửa list `FEEDS` trong `scripts/send_news.py`.
- Muốn đổi số coin: sửa `per_page` và `TOP_N` trong `scripts/send_prices.py`.
