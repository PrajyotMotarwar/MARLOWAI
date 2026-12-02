"""Python SDK client for interacting with the service."""

from typing import Any, Dict, List
from src.app import app
from fastapi.testclient import TestClient


class ServiceClient:
    """Client for automated interactions."""

    def __init__(self) -> None:
        self.client = TestClient(app)

    def health(self) -> Dict[str, Any]:
        res = self.client.get("/health")
        return res.json()

    def list_items(self) -> List[Dict[str, Any]]:
        res = self.client.get("/items")
        return res.json()

    def create_item(self, name: str, category: str, quantity: int, price: float) -> Dict[str, Any]:
        res = self.client.post(
            "/items",
            json={"name": name, "category": category, "quantity": quantity, "price": price},
        )
        return res.json()
