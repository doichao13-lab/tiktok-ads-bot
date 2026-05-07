import os
from dotenv import load_dotenv

load_dotenv()

# TikTok API
TIKTOK_APP_ID = os.getenv("TIKTOK_APP_ID")
TIKTOK_APP_SECRET = os.getenv("TIKTOK_APP_SECRET")
TIKTOK_ADVERTISER_IDS = [x.strip() for x in os.getenv("TIKTOK_ADVERTISER_IDS", "").split(",") if x.strip()]
TIKTOK_ADVERTISER_ID = TIKTOK_ADVERTISER_IDS[0] if TIKTOK_ADVERTISER_IDS else os.getenv("TIKTOK_ADVERTISER_ID", "")
TIKTOK_ACCESS_TOKEN = os.getenv("TIKTOK_ACCESS_TOKEN")
TIKTOK_API_BASE = "https://business-api.tiktok.com/open_api/v1.3"
TIKTOK_REDIRECT_URI = "http://localhost:8080/callback"

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Lark
LARK_WEBHOOK_URL = os.getenv("LARK_WEBHOOK_URL", "").strip()
LARK_APP_ID = os.getenv("LARK_APP_ID", "").strip()
LARK_APP_SECRET = os.getenv("LARK_APP_SECRET", "").strip()
LARK_VERIFICATION_TOKEN = os.getenv("LARK_VERIFICATION_TOKEN", "").strip()
LARK_ENCRYPT_KEY = os.getenv("LARK_ENCRYPT_KEY", "").strip()

# Email
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
EMAIL_RECEIVER = os.getenv("EMAIL_RECEIVER")

# Currency
_currencies_raw = os.getenv("ACCOUNT_CURRENCIES", "")
ACCOUNT_CURRENCIES = {}
for _item in _currencies_raw.split(","):
    if ":" in _item:
        _aid, _cur = _item.strip().split(":", 1)
        ACCOUNT_CURRENCIES[_aid.strip()] = _cur.strip().upper()
USD_TO_VND_RATE = float(os.getenv("USD_TO_VND_RATE", "26368"))

# Auto Rules
RULE_CPC_THRESHOLD = float(os.getenv("RULE_CPC_THRESHOLD", 5000))
RULE_CPA_THRESHOLD = float(os.getenv("RULE_CPA_THRESHOLD", 100000))
RULE_SPEND_NO_CONV = float(os.getenv("RULE_SPEND_NO_CONV", 200000))
RULE_CHECK_INTERVAL = int(os.getenv("RULE_CHECK_INTERVAL", 60))

# Schedule
REPORT_MORNING_HOUR = int(os.getenv("REPORT_MORNING_HOUR", 8))
REPORT_EVENING_HOUR = int(os.getenv("REPORT_EVENING_HOUR", 21))
TIMEZONE = os.getenv("TIMEZONE", "Asia/Ho_Chi_Minh")
