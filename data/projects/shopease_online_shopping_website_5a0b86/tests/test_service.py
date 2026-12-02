"""Automated Pytest Suite for E-Commerce Platform."""

import pytest
from starlette.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_list_products_and_filters(client):
    res = client.get("/api/products")
    assert res.status_code == 200
    products = res.json()
    assert len(products) >= 6

    # Category filter
    footwear_res = client.get("/api/products?category=Footwear")
    assert footwear_res.status_code == 200
    assert all(p["category"] == "Footwear" for p in footwear_res.json())

    # Search filter
    search_res = client.get("/api/products?search=runner")
    assert search_res.status_code == 200
    assert any("runner" in p["name"].lower() for p in search_res.json())


def test_create_product(client):
    payload = {
        "name": "Leather Cardholder Wallet",
        "category": "Accessories",
        "price": 45.00,
        "stock": 15,
        "description": "Full-grain Italian calfskin with RFID protection.",
        "rating": 5.0,
        "image_url": "https://images.unsplash.com/photo-1627123424574-724758594e93"
    }
    res = client.post("/api/products", json=payload)
    assert res.status_code == 201
    created = res.json()
    assert created["id"] > 0
    assert created["name"] == payload["name"]


def test_order_creation_and_stats(client):
    order_payload = {
        "customer_name": "Maya Lin",
        "customer_email": "maya@example.com",
        "shipping_address": "450 Broadway, New York NY",
        "items": [
            {"product_id": 1, "product_name": "UltraBoost Urban Runner", "price": 149.99, "quantity": 1}
        ],
        "total_amount": 149.99,
        "payment_method": "Credit Card"
    }
    res = client.post("/api/orders", json=order_payload)
    assert res.status_code == 201
    data = res.json()
    assert "ORD-" in data["id"]
    assert data["status"] == "Processing"

    # Stats verification
    stats_res = client.get("/api/stats")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_orders"] >= 1
    assert stats["total_revenue"] > 0
