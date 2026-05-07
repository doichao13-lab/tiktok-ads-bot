"""
Tự động kiểm tra và tắt quảng cáo đắt theo ngưỡng cấu hình trong .env
"""
import logging
from tiktok_api import TikTokAPI, STATUS_DISABLE
from config import RULE_CPC_THRESHOLD, RULE_CPA_THRESHOLD, RULE_SPEND_NO_CONV

logger = logging.getLogger(__name__)


def check_and_pause_expensive_ads(api: TikTokAPI) -> list:
    """
    Kiểm tra tất cả ad groups và ads ngày hôm nay.
    Nếu vượt ngưỡng CPC/CPA/spend-without-conversion → tắt tự động.
    Trả về danh sách các ad đã bị tắt.
    """
    paused = []

    # Kiểm tra Ad Groups
    try:
        adgroup_report = api.get_adgroup_report()
        adgroup_list = api.get_adgroups()
        adgroup_map = {str(a["adgroup_id"]): a for a in adgroup_list}

        ids_to_pause = []
        for item in adgroup_report:
            m = item.get("metrics", {})
            dims = item.get("dimensions", {})
            adgroup_id = str(dims.get("adgroup_id", ""))
            adgroup_info = adgroup_map.get(adgroup_id, {})

            if adgroup_info.get("status") == "DISABLE":
                continue

            try:
                spend = float(m.get("spend", 0) or 0)
                cpc = float(m.get("cpc", 0) or 0)
                conv = float(m.get("conversion", 0) or 0)
                cpa = float(m.get("cost_per_conversion", 0) or 0)
            except (TypeError, ValueError):
                continue

            name = adgroup_info.get("adgroup_name", f"AdGroup {adgroup_id}")
            reason = None

            if cpc > RULE_CPC_THRESHOLD and cpc > 0:
                reason = f"CPC = {cpc:,.0f}đ > ngưỡng {RULE_CPC_THRESHOLD:,.0f}đ"
            elif cpa > RULE_CPA_THRESHOLD and cpa > 0:
                reason = f"CPA = {cpa:,.0f}đ > ngưỡng {RULE_CPA_THRESHOLD:,.0f}đ"
            elif spend >= RULE_SPEND_NO_CONV and conv == 0:
                reason = f"Chi {spend:,.0f}đ nhưng 0 conversion"

            if reason and adgroup_id:
                ids_to_pause.append(adgroup_id)
                paused.append({"type": "adgroup", "id": adgroup_id, "name": name, "reason": reason})
                logger.info(f"Auto-pause AdGroup {name}: {reason}")

        if ids_to_pause:
            api.update_adgroup_status(ids_to_pause, STATUS_DISABLE)

    except Exception as e:
        logger.error(f"Lỗi kiểm tra adgroup: {e}")

    # Kiểm tra Ads
    try:
        ad_report = api.get_ad_report()
        ad_list = api.get_ads()
        ad_map = {str(a["ad_id"]): a for a in ad_list}

        ad_ids_to_pause = []
        for item in ad_report:
            m = item.get("metrics", {})
            dims = item.get("dimensions", {})
            ad_id = str(dims.get("ad_id", ""))
            ad_info = ad_map.get(ad_id, {})

            if ad_info.get("status") == "DISABLE":
                continue

            try:
                spend = float(m.get("spend", 0) or 0)
                cpc = float(m.get("cpc", 0) or 0)
                conv = float(m.get("conversion", 0) or 0)
                cpa = float(m.get("cost_per_conversion", 0) or 0)
            except (TypeError, ValueError):
                continue

            name = ad_info.get("ad_name", f"Ad {ad_id}")
            reason = None

            if cpc > RULE_CPC_THRESHOLD and cpc > 0:
                reason = f"CPC = {cpc:,.0f}đ > ngưỡng {RULE_CPC_THRESHOLD:,.0f}đ"
            elif cpa > RULE_CPA_THRESHOLD and cpa > 0:
                reason = f"CPA = {cpa:,.0f}đ > ngưỡng {RULE_CPA_THRESHOLD:,.0f}đ"
            elif spend >= RULE_SPEND_NO_CONV and conv == 0:
                reason = f"Chi {spend:,.0f}đ nhưng 0 conversion"

            if reason and ad_id:
                ad_ids_to_pause.append(ad_id)
                paused.append({"type": "ad", "id": ad_id, "name": name, "reason": reason})
                logger.info(f"Auto-pause Ad {name}: {reason}")

        if ad_ids_to_pause:
            api.update_ad_status(ad_ids_to_pause, STATUS_DISABLE)

    except Exception as e:
        logger.error(f"Lỗi kiểm tra ads: {e}")

    return paused
