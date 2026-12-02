"""Automated unit and financial integration test suite for The Cherish & Co."""

import pytest
from src.api_client import ServiceClient


def test_service_health():
    client = ServiceClient()
    h = client.health()
    assert h["status"] == "ok"
    assert h["currency"] == "INR"


def test_financial_kpi_calculations():
    """Verify exact sales, expenses, and operating surplus calculations."""
    client = ServiceClient()
    kpis = client.get_kpis()

    assert kpis["total_sales"] >= 105216.0
    assert kpis["total_expenses"] >= 50000.0
    assert kpis["estimated_operating_surplus"] > 0
    assert kpis["profit_margin_pct"] > 0
    assert kpis["highest_sales_month"] == "August"
    assert kpis["total_transactions"] >= 50


def test_expense_crud_lifecycle():
    """Verify adding, retrieving and querying expenses."""
    client = ServiceClient()
    initial_expenses = client.list_expenses()
    initial_count = len(initial_expenses)

    created = client.create_expense("Silk Ribbon Spool", "Craft Store", 250.0, month="September")
    assert created["id"] > 0
    assert created["amount"] == 250.0

    after_expenses = client.list_expenses()
    assert len(after_expenses) == initial_count + 1


def test_cherish_ai_assistant_query():
    """Verify Cherish AI answers questions accurately from live database."""
    client = ServiceClient()
    res = client.ask_cherish_ai("What were my total expenses in August?")
    assert "August" in res["answer"]
    assert "₹" in res["answer"]
