from datetime import datetime
from config import ACCOUNT_CURRENCIES, USD_TO_VND_RATE


def get_currency(advertiser_id: str = None) -> str:
    if advertiser_id and advertiser_id in ACCOUNT_CURRENCIES:
        return ACCOUNT_CURRENCIES[advertiser_id]
    return "VND"


def fmt_money(value, currency: str = "VND") -> str:
    try:
        v = float(value)
        if currency == "USD":
            vnd = v * USD_TO_VND_RATE
            return f"${v:,.2f} (~{vnd:,.0f}đ)"
        return f"{v:,.0f}đ"
    except (TypeError, ValueError):
        return "$0.00" if currency == "USD" else "0đ"


def fmt_money_short(value, currency: str = "VND") -> str:
    try:
        v = float(value)
        if currency == "USD":
            return f"${v:,.2f}"
        return f"{v:,.0f}đ"
    except (TypeError, ValueError):
        return "$0.00" if currency == "USD" else "0đ"


def fmt_vnd(value) -> str:
    return fmt_money(value, "VND")


def fmt_num(value) -> str:
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return "0"


def fmt_pct(value) -> str:
    try:
        return f"{float(value):.2f}%"
    except (TypeError, ValueError):
        return "0%"


def _sum_metrics(report_list: list) -> dict:
    totals = {
        "spend": 0, "impressions": 0, "clicks": 0,
        "conversion": 0, "real_time_conversion": 0,
    }
    for item in report_list:
        m = item.get("metrics", {})
        for k in totals:
            try:
                totals[k] += float(m.get(k, 0) or 0)
            except (TypeError, ValueError):
                pass

    totals["ctr"] = (totals["clicks"] / totals["impressions"] * 100) if totals["impressions"] > 0 else 0
    totals["cpc"] = (totals["spend"] / totals["clicks"]) if totals["clicks"] > 0 else 0
    totals["cpm"] = (totals["spend"] / totals["impressions"] * 1000) if totals["impressions"] > 0 else 0
    totals["cpa"] = (totals["spend"] / totals["conversion"]) if totals["conversion"] > 0 else 0
    return totals


def build_telegram_report(
    overall_report: list,
    campaign_report: list,
    period: str = "Hôm nay",
    session: str = "sáng",
    paused_ads: list = None,
    account_label: str = None,
    advertiser_id: str = None,
) -> str:
    totals = _sum_metrics(overall_report)
    currency = get_currency(advertiser_id)
    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    icon = "🌅" if session == "sáng" else "🌙"
    title = f"BÁO CÁO - {account_label}" if account_label else "BÁO CÁO TIKTOK ADS"
    cur_label = "💲 USD" if currency == "USD" else "💵 VNĐ"

    lines = [
        f"{'='*38}",
        f"{icon} *{title}* - Buổi {session.upper()}",
        f"📅 {period}  |  🕐 {now}  |  {cur_label}",
        f"{'='*38}",
        "",
        f"💰 Chi tiêu: *{fmt_money(totals['spend'], currency)}*",
        f"👁 Hiển thị: {fmt_num(totals['impressions'])}",
        f"🖱 Clicks: {fmt_num(totals['clicks'])}",
        f"📈 CTR: {fmt_pct(totals['ctr'])}",
        f"💵 CPC: {fmt_money(totals['cpc'], currency)}",
        f"📊 CPM: {fmt_money(totals['cpm'], currency)}",
        "",
        f"🎯 Conversion: {fmt_num(totals['conversion'])}",
        f"💸 CPA: {fmt_money(totals['cpa'], currency)}",
        "",
    ]

    if campaign_report:
        sorted_camps = sorted(
            campaign_report,
            key=lambda x: float(x.get("metrics", {}).get("spend", 0) or 0),
            reverse=True,
        )[:5]

        lines.append("🏆 *TOP CHIẾN DỊCH:*")
        for i, item in enumerate(sorted_camps, 1):
            m = item.get("metrics", {})
            dims = item.get("dimensions", {})
            name = dims.get("campaign_name", f"ID {dims.get('campaign_id', '?')}")
            spend = fmt_money(m.get("spend", 0), currency)
            cpc = fmt_money_short(m.get("cpc", 0), currency)
            lines.append(f"  {i}. {name}")
            lines.append(f"     Chi tiêu: {spend} | CPC: {cpc}")
        lines.append("")

    if paused_ads:
        lines.append("⚠️ *TỰ ĐỘNG TẮT QUẢNG CÁO ĐẮT:*")
        for ad in paused_ads:
            lines.append(f"  🔴 {ad['name']} → {ad['reason']}")
        lines.append("")

    lines.append("📱 Dùng /help để xem lệnh điều khiển")

    return "\n".join(lines)


def build_email_html(
    overall_report: list,
    campaign_report: list,
    period: str = "Hôm nay",
    session: str = "sáng",
    paused_ads: list = None,
    advertiser_id: str = None,
) -> str:
    totals = _sum_metrics(overall_report)
    currency = get_currency(advertiser_id)
    now = datetime.now().strftime("%d/%m/%Y %H:%M")

    camp_rows = ""
    if campaign_report:
        sorted_camps = sorted(
            campaign_report,
            key=lambda x: float(x.get("metrics", {}).get("spend", 0) or 0),
            reverse=True,
        )[:10]
        for item in sorted_camps:
            m = item.get("metrics", {})
            dims = item.get("dimensions", {})
            name = dims.get("campaign_name", f"ID {dims.get('campaign_id', '?')}")
            camp_rows += f"""
            <tr>
                <td style="padding:8px;border-bottom:1px solid #eee">{name}</td>
                <td style="padding:8px;border-bottom:1px solid #eee;text-align:right">{fmt_money(m.get('spend',0), currency)}</td>
                <td style="padding:8px;border-bottom:1px solid #eee;text-align:right">{fmt_num(m.get('impressions',0))}</td>
                <td style="padding:8px;border-bottom:1px solid #eee;text-align:right">{fmt_pct(m.get('ctr',0))}</td>
                <td style="padding:8px;border-bottom:1px solid #eee;text-align:right">{fmt_money_short(m.get('cpc',0), currency)}</td>
                <td style="padding:8px;border-bottom:1px solid #eee;text-align:right">{fmt_num(m.get('conversion',0))}</td>
            </tr>"""

    paused_html = ""
    if paused_ads:
        rows = "".join(
            f'<li style="color:#e74c3c;margin:4px 0"><b>{a["name"]}</b> — {a["reason"]}</li>'
            for a in paused_ads
        )
        paused_html = f"""
        <div style="background:#fff5f5;border:1px solid #e74c3c;border-radius:8px;padding:16px;margin-top:20px">
            <h3 style="color:#e74c3c;margin:0 0 8px">⚠️ Tự động tắt quảng cáo đắt</h3>
            <ul style="margin:0;padding-left:20px">{rows}</ul>
        </div>"""

    return f"""
    <!DOCTYPE html>
    <html><head><meta charset="UTF-8"></head>
    <body style="font-family:Arial,sans-serif;max-width:700px;margin:0 auto;padding:20px;color:#333">
        <div style="background:linear-gradient(135deg,#fe2c55,#25f4ee);padding:20px;border-radius:12px;text-align:center;margin-bottom:20px">
            <h1 style="color:white;margin:0;font-size:24px">📊 Báo cáo TikTok Ads</h1>
            <p style="color:rgba(255,255,255,0.9);margin:5px 0 0">Buổi {session} — {period} — {now}</p>
        </div>

        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px">
            {"".join([
                f'<div style="background:#f8f9fa;border-radius:8px;padding:16px;text-align:center"><div style="font-size:16px;font-weight:bold;color:#fe2c55">{val}</div><div style="font-size:12px;color:#666;margin-top:4px">{lbl}</div></div>'
                for lbl, val in [
                    ("Chi tiêu", fmt_money(totals["spend"], currency)),
                    ("Impressions", fmt_num(totals["impressions"])),
                    ("Clicks", fmt_num(totals["clicks"])),
                    ("CTR", fmt_pct(totals["ctr"])),
                    ("CPC", fmt_money_short(totals["cpc"], currency)),
                    ("Conversion", fmt_num(totals["conversion"])),
                    ("CPA", fmt_money_short(totals["cpa"], currency)),
                    ("CPM", fmt_money_short(totals["cpm"], currency)),
                ]
            ])}
        </div>

        <h3 style="color:#333;border-bottom:2px solid #fe2c55;padding-bottom:8px">Hiệu suất chiến dịch</h3>
        <table style="width:100%;border-collapse:collapse;font-size:14px">
            <thead>
                <tr style="background:#fe2c55;color:white">
                    <th style="padding:10px;text-align:left">Chiến dịch</th>
                    <th style="padding:10px;text-align:right">Chi tiêu</th>
                    <th style="padding:10px;text-align:right">Hiển thị</th>
                    <th style="padding:10px;text-align:right">CTR</th>
                    <th style="padding:10px;text-align:right">CPC</th>
                    <th style="padding:10px;text-align:right">Conv.</th>
                </tr>
            </thead>
            <tbody>{camp_rows}</tbody>
        </table>

        {paused_html}

        <p style="text-align:center;color:#999;font-size:12px;margin-top:30px">
            TikTok Ads Bot — {now}
        </p>
    </body></html>
    """
