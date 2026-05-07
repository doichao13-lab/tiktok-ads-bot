"""
Script chạy một lần — gửi báo cáo TikTok Ads vào Telegram + Lark.
Dùng cho GitHub Actions (không cần bot polling).

Usage:
  python run_report.py          # tự động phát hiện sáng/tối theo giờ UTC
  python run_report.py sáng     # gửi báo cáo sáng
  python run_report.py tối      # gửi báo cáo tối
"""
import sys
import logging
from datetime import datetime, timezone
import requests

from tiktok_api import TikTokAPI
from report_builder import build_telegram_report
from auto_rules import check_and_pause_expensive_ads
from lark_notify import send_lark_report
from config import (
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
    TIKTOK_ADVERTISER_IDS,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def send_telegram(text: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.warning("Thiếu TELEGRAM_BOT_TOKEN hoặc TELEGRAM_CHAT_ID")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        resp = requests.post(
            url,
            json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"},
            timeout=15,
        )
        if not resp.ok:
            logger.error(f"Telegram error: {resp.status_code} {resp.text}")
        else:
            logger.info("Đã gửi Telegram")
    except Exception as e:
        logger.error(f"Lỗi gửi Telegram: {e}")


def get_all_apis():
    ids = TIKTOK_ADVERTISER_IDS or []
    return [TikTokAPI(advertiser_id=aid) for aid in ids] if ids else [TikTokAPI()]


def short_id(aid: str) -> str:
    return f"...{str(aid)[-6:]}"


def detect_session() -> str:
    hour_utc = datetime.now(timezone.utc).hour
    # 1:00 AM UTC = 8:00 AM Vietnam → sáng
    # 14:00 UTC   = 9:00 PM Vietnam → tối
    return "sáng" if hour_utc < 7 else "tối"


def main():
    arg = sys.argv[1].strip() if len(sys.argv) > 1 else "auto"
    session = detect_session() if arg == "auto" else arg

    logger.info(f"=== Gửi báo cáo buổi {session.upper()} ===")
    today = datetime.now().strftime("%d/%m/%Y")
    apis = get_all_apis()

    for api in apis:
        label = f"Tài khoản {short_id(api.advertiser_id)}"
        try:
            paused = check_and_pause_expensive_ads(api)
            overall = api.get_report()
            campaigns = api.get_campaign_report()
            text = build_telegram_report(
                overall, campaigns, today, session, paused,
                account_label=label, advertiser_id=api.advertiser_id,
            )

            send_telegram(text)

            try:
                send_lark_report(text, session)
                logger.info(f"Đã gửi Lark: {label}")
            except Exception as e:
                logger.error(f"Lỗi Lark {label}: {e}")

        except Exception as e:
            logger.error(f"Lỗi {label}: {e}")
            send_telegram(f"❌ Lỗi báo cáo {label}: {e}")

    logger.info("=== Hoàn tất ===")


if __name__ == "__main__":
    main()
