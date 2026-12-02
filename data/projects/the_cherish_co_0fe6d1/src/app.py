"""FastAPI REST Service for The Cherish & Co Finance & Sales Analytics Platform."""

from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from src.models import db, Expense, ExpenseCreate, Sale, SaleCreate

app = FastAPI(
    title="The Cherish & Co – Business Finance API",
    description="Production-grade financial analytics and expense management system for The Cherish & Co.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AIChatRequest(BaseModel):
    query: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "The Cherish & Co Finance Engine",
        "version": "2.0.0",
        "currency": "INR",
    }


# --- Analytics & Financial Metrics ---
@app.get("/api/finance/kpi")
def get_kpis():
    return db.get_kpis()


@app.get("/api/finance/monthly")
def get_monthly_breakdown():
    return db.get_monthly_breakdown()


@app.get("/api/finance/categories")
def get_categories():
    return {
        "categories": db.categories,
        "breakdown": db.get_category_breakdown(),
    }


@app.get("/api/finance/vendors")
def get_vendors():
    return db.get_vendor_leaderboard()


# --- Expense Management ---
@app.get("/api/expenses", response_model=List[Expense])
def list_expenses(
    month: Optional[str] = None,
    category: Optional[str] = None,
    vendor: Optional[str] = None,
    q: Optional[str] = None,
):
    items = list(db.expenses.values())
    if month:
        items = [e for e in items if e.month.lower() == month.lower()]
    if category:
        items = [e for e in items if e.category.lower() == category.lower()]
    if vendor:
        items = [e for e in items if vendor.lower() in e.vendor.lower()]
    if q:
        query_l = q.lower()
        items = [
            e for e in items
            if query_l in e.description.lower() or query_l in e.vendor.lower() or query_l in e.category.lower()
        ]
    return sorted(items, key=lambda x: x.id, reverse=True)


@app.post("/api/expenses", response_model=Expense, status_code=201)
def create_expense(payload: ExpenseCreate):
    return db.add_expense(payload)


@app.delete("/api/expenses/{expense_id}")
def delete_expense(expense_id: int):
    success = db.delete_expense(expense_id)
    if not success:
        raise HTTPException(status_code=404, detail="Expense record not found")
    return {"status": "deleted", "id": expense_id}


# --- Sales Management ---
@app.get("/api/sales", response_model=List[Sale])
def list_sales(month: Optional[str] = None):
    items = list(db.sales.values())
    if month:
        items = [s for s in items if s.month.lower() == month.lower()]
    return sorted(items, key=lambda x: x.id, reverse=True)


@app.post("/api/sales", response_model=Sale, status_code=201)
def create_sale(payload: SaleCreate):
    return db.add_sale(payload)


@app.delete("/api/sales/{sale_id}")
def delete_sale(sale_id: int):
    success = db.delete_sale(sale_id)
    if not success:
        raise HTTPException(status_code=404, detail="Sale record not found")
    return {"status": "deleted", "id": sale_id}


# --- Cherish AI Financial Assistant ---
@app.post("/api/ai/ask")
def ask_cherish_ai(req: AIChatRequest):
    answer = db.query_cherish_ai(req.query)
    return {"query": req.query, "answer": answer}


# Mount static web UI
app.mount("/", StaticFiles(directory="src/static", html=True), name="static")
