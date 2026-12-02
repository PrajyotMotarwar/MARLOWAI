"""Automated unit and integration test suite."""

import pytest
from src.api_client import ServiceClient


def test_service_health():
    client = ServiceClient()
    h = client.health()
    assert h["status"] == "ok"


def test_item_crud_lifecycle():
    client = ServiceClient()
    initial = client.list_items()
    count_before = len(initial)

    created = client.create_item("Quantum Sensor", "hardware", 10, 49.99)
    assert created["name"] == "Quantum Sensor"
    assert created["id"] > 0

    after = client.list_items()
    assert len(after) == count_before + 1
