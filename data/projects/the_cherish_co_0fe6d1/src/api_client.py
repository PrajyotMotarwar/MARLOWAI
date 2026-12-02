"""Python Test and SDK Client for The Cherish & Co Finance Platform."""

from typing import Any, Dict, List
from src.app import app
from fastapi.testclient import TestClient


class ServiceClient:
    """Automated client for finance calculations and API verification."""

    def __init__(self) -> None:
        self.client = TestClient(app)

    def health(self) -> Dict[str, Any]:
        res = self.client.get("/health")
        return res.json()

    def get_kpis(self) -> Dict[str, Any]:
        res = self.client.get("/api/finance/kpi")
        return res.json()

    def list_expenses(self, month: str = None) -> List[Dict[str, Any]]:
        params = {"month": month} if month else {}
        res = self.client.get("/api/expenses", params=params)
        return res.json()

    def create_expense(self, description: str, vendor: str, amount: float, month: str = "August") -> Dict[str, Any]:
        res = self.client.post(
            "/api/expenses",
            json={
                "date": "2026-08-30",
                "month": month,
                "description": description,
                "vendor": vendor,
                "amount": amount,
                "category": "Jewellery and Accessories",
                "payment_method": "UPI",
            },
        )
        return res.json()

    def list_sales(self) -> List[Dict[str, Any]]:
        res = self.client.get("/api/sales")
        return res.json()

    def ask_cherish_ai(self, query: str) -> Dict[str, Any]:
        res = self.client.post("/api/ai/ask", json={"query": query})
        return res.json()
