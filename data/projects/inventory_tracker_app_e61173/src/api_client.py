"""Client SDK for Inventory Tracker App."""

from typing import List, Dict, Any, Optional
import requests


class UniversalServiceClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def get_records(self, category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        params = {}
        if category:
            params["category"] = category
        if search:
            params["search"] = search
        res = requests.get(f"{self.base_url}/api/records", params=params, timeout=5)
        res.raise_for_status()
        return res.json()

    def create_record(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = requests.post(f"{self.base_url}/api/records", json=payload, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_stats(self) -> Dict[str, Any]:
        res = requests.get(f"{self.base_url}/api/stats", timeout=5)
        res.raise_for_status()
        return res.json()
