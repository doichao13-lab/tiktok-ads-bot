"""
Gửi thông báo/báo cáo vào Lark qua Custom Bot Webhook.
Không cần App ID/Secret — chỉ cần webhook URL từ group Lark.
"""
import requests
import logging
from config import LARK_WEBHOOK_URL

logger = logging.getLogger(__name__)


def send_lark_text(text: str, webhook_url: str = None) -> bool:
    url = webhook_url or LARK_WEBHOOK_URL
    if not url:
        return False
    try:
        resp = requests.post(url, json={"msg_type": "text", "content": {"text": text}}, timeout=10)
        result = resp.json()
        if result.get("code", 0) != 0:
            logger.error(f"Lark webhook lỗi: {result}")
            return False
        return True
    except Exception as e:
        logger.error(f"Lỗi gửi Lark: {e}")
        return False


def send_lark_card(title: str, content: str, color: str = "blue", webhook_url: str = None) -> bool:
    url = webhook_url or LARK_WEBHOOK_URL
    if not url:
        return False
    card = {
        "msg_type": "interactive",
        "card": {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {"tag": "plain_text", "content": title},
                "template": color,
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {"tag": "lark_md", "content": content},
                }
            ],
        },
    }
    try:
        resp = requests.post(url, json=card, timeout=10)
        result = resp.json()
        if result.get("code", 0) != 0:
            logger.error(f"Lark card lỗi: {result}")
            return False
        return True
    except Exception as e:
        logger.error(f"Lỗi gửi Lark card: {e}")
        return False


def send_lark_report(report_text: str, session: str = "sáng"):
    """Gửi báo cáo TikTok Ads vào Lark dưới dạng card đẹp."""
    color = "orange" if session == "sáng" else "indigo"
    icon = "🌅" if session == "sáng" else "🌙"
    title = f"{icon} TikTok Ads Report — Buổi {session}"
    return send_lark_card(title, report_text, color)


def send_lark_alert(message: str):
    """Gửi cảnh báo (auto-pause) vào Lark."""
    return send_lark_card("⚠️ Cảnh báo TikTok Ads", message, color="red")
