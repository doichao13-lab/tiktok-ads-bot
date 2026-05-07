import requests
from datetime import datetime, timedelta
from config import TIKTOK_API_BASE, TIKTOK_ACCESS_TOKEN, TIKTOK_ADVERTISER_ID

METRICS = [
    "spend", "impressions", "clicks", "ctr", "cpc", "cpm",
    "conversion", "cost_per_conversion", "conversion_rate",
    "real_time_conversion", "real_time_cost_per_conversion",
]

STATUS_ENABLE = "ENABLE"
STATUS_DISABLE = "DISABLE"
STATUS_DELETE = "DELETE"


class TikTokAPI:
    def __init__(self, access_token: str = None, advertiser_id: str = None):
        self.token = access_token or TIKTOK_ACCESS_TOKEN
        self.advertiser_id = advertiser_id or TIKTOK_ADVERTISER_ID
        self.session = requests.Session()
        self.session.headers.update({
            "Access-Token": self.token,
            "Content-Type": "application/json",
        })

    def _get(self, endpoint: str, params: dict) -> dict:
        resp = self.session.get(f"{TIKTOK_API_BASE}{endpoint}", params=params)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            raise Exception(f"TikTok API error [{data.get('code')}]: {data.get('message')}")
        return data["data"]

    def _post(self, endpoint: str, payload: dict) -> dict:
        resp = self.session.post(f"{TIKTOK_API_BASE}{endpoint}", json=payload)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            raise Exception(f"TikTok API error [{data.get('code')}]: {data.get('message')}")
        return data["data"]

    # ─── REPORT ───────────────────────────────────────────────────────────────

    def get_report(self, start_date: str = None, end_date: str = None,
                   dimensions: list = None, level: str = "AUCTION_ADVERTISER") -> list:
        today = datetime.now().strftime("%Y-%m-%d")
        params = {
            "advertiser_id": self.advertiser_id,
            "report_type": "BASIC",
            "data_level": level,
            "dimensions": '["stat_time_day"]' if dimensions is None else str(dimensions).replace("'", '"'),
            "metrics": str(METRICS).replace("'", '"'),
            "start_date": start_date or today,
            "end_date": end_date or today,
            "page": 1,
            "page_size": 50,
        }
        result = self._get("/report/integrated/get/", params)
        return result.get("list", [])

    def get_campaign_report(self, start_date: str = None, end_date: str = None) -> list:
        today = datetime.now().strftime("%Y-%m-%d")
        params = {
            "advertiser_id": self.advertiser_id,
            "report_type": "BASIC",
            "data_level": "AUCTION_CAMPAIGN",
            "dimensions": '["campaign_id", "stat_time_day"]',
            "metrics": str(METRICS).replace("'", '"'),
            "start_date": start_date or today,
            "end_date": end_date or today,
            "page": 1,
            "page_size": 50,
        }
        return self._get("/report/integrated/get/", params).get("list", [])

    def get_adgroup_report(self, start_date: str = None, end_date: str = None) -> list:
        today = datetime.now().strftime("%Y-%m-%d")
        params = {
            "advertiser_id": self.advertiser_id,
            "report_type": "BASIC",
            "data_level": "AUCTION_ADGROUP",
            "dimensions": '["adgroup_id", "stat_time_day"]',
            "metrics": str(METRICS).replace("'", '"'),
            "start_date": start_date or today,
            "end_date": end_date or today,
            "page": 1,
            "page_size": 100,
        }
        return self._get("/report/integrated/get/", params).get("list", [])

    def get_ad_report(self, start_date: str = None, end_date: str = None) -> list:
        today = datetime.now().strftime("%Y-%m-%d")
        params = {
            "advertiser_id": self.advertiser_id,
            "report_type": "BASIC",
            "data_level": "AUCTION_AD",
            "dimensions": '["ad_id", "stat_time_day"]',
            "metrics": str(METRICS).replace("'", '"'),
            "start_date": start_date or today,
            "end_date": end_date or today,
            "page": 1,
            "page_size": 100,
        }
        return self._get("/report/integrated/get/", params).get("list", [])

    # ─── CAMPAIGNS ────────────────────────────────────────────────────────────

    def get_campaigns(self) -> list:
        params = {
            "advertiser_id": self.advertiser_id,
            "fields": '["campaign_name","budget","objective_type","operation_status","campaign_type","create_time"]',
            "page": 1,
            "page_size": 100,
        }
        return self._get("/campaign/get/", params).get("list", [])

    def update_campaign_status(self, campaign_ids: list, status: str) -> dict:
        return self._post("/campaign/status/update/", {
            "advertiser_id": self.advertiser_id,
            "campaign_ids": campaign_ids,
            "operation_status": status,
        })

    def update_campaign_budget(self, campaign_id: str, budget: float) -> dict:
        return self._post("/campaign/budget/update/", {
            "advertiser_id": self.advertiser_id,
            "campaign_id": campaign_id,
            "budget": budget,
        })

    # ─── AD GROUPS ────────────────────────────────────────────────────────────

    def get_adgroups(self, campaign_id: str = None) -> list:
        params = {
            "advertiser_id": self.advertiser_id,
            "fields": '["adgroup_name","campaign_id","budget","bid_price","operation_status"]',
            "page": 1,
            "page_size": 100,
        }
        if campaign_id:
            params["campaign_ids"] = f'["{campaign_id}"]'
        return self._get("/adgroup/get/", params).get("list", [])

    def update_adgroup_status(self, adgroup_ids: list, status: str) -> dict:
        return self._post("/adgroup/status/update/", {
            "advertiser_id": self.advertiser_id,
            "adgroup_ids": adgroup_ids,
            "operation_status": status,
        })

    def update_adgroup_budget(self, adgroup_id: str, budget: float) -> dict:
        return self._post("/adgroup/update/", {
            "advertiser_id": self.advertiser_id,
            "adgroup_id": adgroup_id,
            "budget": budget,
        })

    def update_adgroup_bid(self, adgroup_id: str, bid: float) -> dict:
        return self._post("/adgroup/update/", {
            "advertiser_id": self.advertiser_id,
            "adgroup_id": adgroup_id,
            "bid_price": bid,
        })

    # ─── ADS ──────────────────────────────────────────────────────────────────

    def get_ads(self, adgroup_id: str = None) -> list:
        params = {
            "advertiser_id": self.advertiser_id,
            "fields": '["ad_name","adgroup_id","campaign_id","operation_status"]',
            "page": 1,
            "page_size": 100,
        }
        if adgroup_id:
            params["adgroup_ids"] = f'["{adgroup_id}"]'
        return self._get("/ad/get/", params).get("list", [])

    def update_ad_status(self, ad_ids: list, status: str) -> dict:
        return self._post("/ad/status/update/", {
            "advertiser_id": self.advertiser_id,
            "ad_ids": ad_ids,
            "operation_status": status,
        })

    # ─── ADVERTISER INFO ──────────────────────────────────────────────────────

    def get_advertiser_info(self) -> dict:
        params = {
            "advertiser_ids": f'["{self.advertiser_id}"]',
            "fields": '["name","currency","timezone","status","balance"]',
        }
        result = self._get("/advertiser/info/", params)
        items = result.get("list", [])
        return items[0] if items else {}
