"""FastAPI Backend Server for ShopEase – Online Shopping Website E-Commerce Platform."""

import os
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.models import (
    db,
    Product,
    ProductCreate,
    Order,
    OrderCreate,
)

app = FastAPI(
    title="ShopEase – Online Shopping Website API",
    description="High-performance modern e-commerce catalog, cart, and orders API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "ShopEase – Online Shopping Website", "version": "1.0.0"}


@app.get("/api/products", response_model=List[Product])
def list_products(category: Optional[str] = Query(None), search: Optional[str] = Query(None)):
    return db.list_products(category=category, search=search)


@app.get("/api/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    prod = db.get_product(product_id)
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")
    return prod


@app.post("/api/products", response_model=Product, status_code=201)
def create_product(payload: ProductCreate):
    return db.add_product(payload)


@app.post("/api/orders", response_model=Order, status_code=201)
def place_order(payload: OrderCreate):
    if not payload.items:
        raise HTTPException(status_code=400, detail="Cannot create an empty order.")
    return db.create_order(payload)


@app.get("/api/orders", response_model=List[Order])
def list_orders():
    return db.list_orders()


@app.get("/api/stats")
def get_stats():
    return db.get_stats()


# Mount static frontend
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True)
