"""E-Commerce & Retail Store Multi-Page Suite Generator for Marlow AI.

Generates:
- src/models.py (Pydantic models, Product, Order, Inventory)
- src/app.py (FastAPI REST backend with Cart, Orders, Products, Stats endpoints)
- src/api_client.py (Client SDK)
- tests/test_service.py (Automated pytest test suite)
- src/static/ (Multi-page responsive storefront: index.html, products.html, cart.html, orders.html, admin.html, styles.css, store.js)
"""

from typing import Dict, Any


def get_ecommerce_models() -> str:
    return '''"""Pydantic entities and repository for E-Commerce Store."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2)
    category: str
    price: float = Field(..., gt=0)
    stock: int = Field(default=10, ge=0)
    description: str = ""
    rating: float = 4.8
    image_url: str = "https://images.unsplash.com/photo-1542291026-7eec264c27ff"


class Product(ProductCreate):
    id: int
    created_at: int = Field(default_factory=lambda: int(time.time()))


class OrderItem(BaseModel):
    product_id: int
    product_name: str
    price: float
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    customer_name: str
    customer_email: str
    shipping_address: str
    items: List[OrderItem]
    total_amount: float
    payment_method: str = "Credit Card"


class Order(OrderCreate):
    id: str
    status: str = "Processing"
    tracking_number: str
    created_at: int = Field(default_factory=lambda: int(time.time()))


INITIAL_PRODUCTS = [
    {"id": 1, "name": "UltraBoost Urban Runner", "category": "Footwear", "price": 149.99, "stock": 24, "rating": 4.9, "description": "High-responsive cloud cushion sole with breathable mesh upper.", "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff"},
    {"id": 2, "name": "Minimalist Matte Daypack", "category": "Accessories", "price": 119.50, "stock": 18, "rating": 4.7, "description": "Weather-resistant recycled canvas with dedicated 16-inch laptop pocket.", "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62"},
    {"id": 3, "name": "Acoustic Pro ANC Headphones", "category": "Audio", "price": 199.00, "stock": 12, "rating": 4.8, "description": "Active noise cancellation with 40-hour battery life and spatial audio.", "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e"},
    {"id": 4, "name": "Ceramic Artisan Coffee Dripper", "category": "Home", "price": 34.00, "stock": 35, "rating": 4.6, "description": "Hand-glazed pour over cone for precision extraction.", "image_url": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd"},
    {"id": 5, "name": "Titanium Chrono Field Watch", "category": "Accessories", "price": 289.00, "stock": 8, "rating": 4.9, "description": "Grade 5 titanium casing with sapphire crystal and automatic movement.", "image_url": "https://images.unsplash.com/photo-1524805444758-089113d48a6d"},
    {"id": 6, "name": "Heavyweight French Terry Hoodie", "category": "Apparel", "price": 89.00, "stock": 28, "rating": 4.7, "description": "100% organic loopback cotton with double-needle ribbed hems.", "image_url": "https://images.unsplash.com/photo-1556905055-8f358a7a47b2"},
]


class EcommerceDatabase:
    def __init__(self):
        self.products: List[Product] = [Product(**p) for p in INITIAL_PRODUCTS]
        self.orders: List[Order] = [
            Order(
                id="ORD-84920",
                customer_name="Sophia Vance",
                customer_email="sophia@example.com",
                shipping_address="742 Evergreen Terrace, Seattle WA",
                items=[OrderItem(product_id=1, product_name="UltraBoost Urban Runner", price=149.99, quantity=1)],
                total_amount=149.99,
                status="Shipped",
                tracking_number="TRK-93821092-US",
                payment_method="Apple Pay",
            ),
            Order(
                id="ORD-71043",
                customer_name="Liam Thorne",
                customer_email="liam.thorne@example.com",
                shipping_address="120 Market Street, San Francisco CA",
                items=[OrderItem(product_id=3, product_name="Acoustic Pro ANC Headphones", price=199.00, quantity=1)],
                total_amount=199.00,
                status="Delivered",
                tracking_number="TRK-10928341-US",
                payment_method="Credit Card",
            ),
        ]

    def list_products(self, category: Optional[str] = None, search: Optional[str] = None) -> List[Product]:
        items = self.products
        if category and category.lower() != "all":
            items = [p for p in items if p.category.lower() == category.lower()]
        if search:
            q = search.lower().strip()
            items = [p for p in items if q in p.name.lower() or q in p.description.lower()]
        return items

    def get_product(self, product_id: int) -> Optional[Product]:
        for p in self.products:
            if p.id == product_id:
                return p
        return None

    def add_product(self, payload: ProductCreate) -> Product:
        next_id = max([p.id for p in self.products], default=0) + 1
        new_prod = Product(id=next_id, **payload.model_dump())
        self.products.append(new_prod)
        return new_prod

    def create_order(self, payload: OrderCreate) -> Order:
        order_num = f"ORD-{int(time.time() * 1000) % 100000}"
        tracking = f"TRK-{int(time.time())}-US"
        order = Order(
            id=order_num,
            tracking_number=tracking,
            **payload.model_dump(),
        )
        # Deduct stock
        for item in payload.items:
            prod = self.get_product(item.product_id)
            if prod:
                prod.stock = max(0, prod.stock - item.quantity)
        self.orders.insert(0, order)
        return order

    def list_orders(self) -> List[Order]:
        return self.orders

    def get_stats(self) -> Dict[str, Any]:
        total_revenue = sum(o.total_amount for o in self.orders)
        total_orders = len(self.orders)
        total_products = len(self.products)
        low_stock = sum(1 for p in self.products if p.stock < 10)
        return {
            "total_revenue": round(total_revenue, 2),
            "total_orders": total_orders,
            "total_products": total_products,
            "low_stock_items": low_stock,
            "categories": sorted(list({p.category for p in self.products})),
        }


db = EcommerceDatabase()
'''


def get_ecommerce_app(project_name: str) -> str:
    return f'''"""FastAPI Backend Server for {project_name} E-Commerce Platform."""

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
    title="{project_name} API",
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
    return {{"status": "healthy", "service": "{project_name}", "version": "1.0.0"}}


@app.get("/api/products", response_model=List[Product])
def list_products(category: Optional[str] = Query(None), search: Optional[str] = Query(None)):
    return db.list_products(category=category, search=search)


@app.get("/api/products/{{product_id}}", response_model=Product)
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
'''


def get_ecommerce_client() -> str:
    return '''"""Python Client SDK for E-Commerce Store."""

from typing import List, Dict, Any, Optional
import requests


class EcommerceClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def get_products(self, category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        params = {}
        if category:
            params["category"] = category
        if search:
            params["search"] = search
        res = requests.get(f"{self.base_url}/api/products", params=params, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_product(self, product_id: int) -> Dict[str, Any]:
        res = requests.get(f"{self.base_url}/api/products/{product_id}", timeout=5)
        res.raise_for_status()
        return res.json()

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = requests.post(f"{self.base_url}/api/orders", json=payload, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_orders(self) -> List[Dict[str, Any]]:
        res = requests.get(f"{self.base_url}/api/orders", timeout=5)
        res.raise_for_status()
        return res.json()

    def get_stats(self) -> Dict[str, Any]:
        res = requests.get(f"{self.base_url}/api/stats", timeout=5)
        res.raise_for_status()
        return res.json()
'''


def get_ecommerce_tests() -> str:
    return '''"""Automated Pytest Suite for E-Commerce Platform."""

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
'''


def _render_sidebar(project_name: str, active_page: str) -> str:
    pages = [
        ("index.html", "🛍️", "Storefront", "Home & Featured Drops"),
        ("products.html", "📦", "Catalog", "All Products & Filters"),
        ("cart.html", "🛒", "Cart", "Shopping Cart & Checkout"),
        ("orders.html", "🚚", "Orders", "Order Tracking & History"),
        ("admin.html", "📊", "Inventory", "Stock & Product Admin"),
    ]
    links = []
    for href, icon, label, full_title in pages:
        cls = "nav-link active" if href == active_page else "nav-link"
        links.append(f'<a href="{href}" class="{cls}" title="{full_title}"><span>{icon}</span> <span>{label}</span></a>')
    links_html = "\n            ".join(links)

    return f"""
    <aside>
        <div class="brand">
            <div class="brand-logo">S</div>
            <div class="brand-text">
                <h1>{project_name}</h1>
                <p>Digital Retail Suite</p>
            </div>
        </div>
        <nav>
            {links_html}
        </nav>
        <div class="nav-divider"></div>
        <div class="page-indicator">
            🌐 Multi-Page Store<br/>
            <span style="font-size:10px; opacity:0.8;">Page: {active_page}</span>
        </div>
    </aside>
"""


def get_ecommerce_css() -> str:
    return """/* Modern E-Commerce Responsive Design System */
:root {
    --primary: #4F46E5;
    --primary-hover: #4338CA;
    --primary-light: rgba(79, 70, 229, 0.12);
    --accent: #06B6D4;
    --bg: #0F172A;
    --card: #1E293B;
    --border: #334155;
    --text: #F8FAFC;
    --text-muted: #94A3B8;
    --emerald: #10B981;
    --rose: #F43F5E;
    --radius-sm: 8px;
    --radius-md: 14px;
    --radius-lg: 20px;
    --shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.4);
}

* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
body { background: var(--bg); color: var(--text); display: flex; min-height: 100vh; }

aside {
    width: 250px;
    background: #0B1120;
    border-right: 1px solid var(--border);
    padding: 24px 18px;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}

.brand { display: flex; align-items: center; gap: 12px; margin-bottom: 28px; }
.brand-logo {
    width: 40px; height: 40px; border-radius: 12px; background: linear-gradient(135deg, var(--primary), var(--accent));
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 20px; color: #fff;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4);
}
.brand-text h1 { font-size: 15px; font-weight: 800; color: #fff; }
.brand-text p { font-size: 10px; color: var(--accent); text-transform: uppercase; font-weight: 700; }

nav { display: flex; flex-direction: column; gap: 6px; }
.nav-link {
    display: flex; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 10px;
    color: var(--text-muted); text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.2s;
}
.nav-link:hover { background: var(--primary-light); color: #fff; }
.nav-link.active { background: var(--primary); color: #fff; box-shadow: 0 4px 12px rgba(79, 70, 229, 0.35); }

.nav-divider { height: 1px; background: var(--border); margin: 16px 0; }
.page-indicator {
    margin-top: auto; padding: 10px 12px; border-radius: 8px; background: rgba(6, 182, 212, 0.1);
    border: 1px solid rgba(6, 182, 212, 0.25); color: var(--accent); font-size: 11px; text-align: center; font-weight: 600;
}

main { flex: 1; padding: 32px 40px; overflow-y: auto; max-width: 1400px; }
header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; flex-wrap: wrap; gap: 16px; }
.header-title h2 { font-size: 24px; font-weight: 800; color: #fff; }
.header-title p { font-size: 13px; color: var(--text-muted); margin-top: 4px; }

/* Buttons & Controls */
.btn {
    display: inline-flex; align-items: center; gap: 8px; padding: 9px 18px; border-radius: 10px;
    font-size: 13px; font-weight: 600; border: none; cursor: pointer; transition: all 0.2s;
}
.btn-primary { background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-hover); transform: translateY(-1px); }
.btn-outline { background: transparent; border: 1px solid var(--border); color: var(--text); }
.btn-outline:hover { background: var(--primary-light); border-color: var(--primary); }

.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 28px; }
.kpi-card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px 20px; box-shadow: var(--shadow); }
.kpi-label { font-size: 11px; text-transform: uppercase; font-weight: 700; color: var(--text-muted); margin-bottom: 6px; }
.kpi-val { font-size: 24px; font-weight: 800; color: #fff; }

/* Product Grid */
.product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 22px; margin-top: 20px; }
.product-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 16px; overflow: hidden;
    display: flex; flex-direction: column; transition: transform 0.2s, box-shadow 0.2s;
}
.product-card:hover { transform: translateY(-4px); box-shadow: 0 10px 25px rgba(0,0,0,0.5); border-color: var(--primary); }
.product-img { width: 100%; height: 180px; object-fit: cover; background: #000; }
.product-body { padding: 18px; display: flex; flex-direction: column; flex: 1; }
.product-cat { font-size: 11px; font-weight: 700; color: var(--accent); text-transform: uppercase; margin-bottom: 4px; }
.product-name { font-size: 16px; font-weight: 700; color: #fff; margin-bottom: 6px; }
.product-desc { font-size: 12px; color: var(--text-muted); line-height: 1.4; flex: 1; margin-bottom: 14px; }
.product-footer { display: flex; justify-content: space-between; align-items: center; }
.product-price { font-size: 18px; font-weight: 800; color: #fff; }

/* Cart and Tables */
.table-card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 24px; margin-top: 20px; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th { text-align: left; padding: 12px; font-size: 11px; color: var(--text-muted); text-transform: uppercase; border-bottom: 1px solid var(--border); }
td { padding: 14px 12px; border-bottom: 1px solid rgba(51, 65, 85, 0.4); }

.badge { display: inline-block; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; }
.badge-shipped { background: rgba(6, 182, 212, 0.15); color: var(--accent); }
.badge-delivered { background: rgba(16, 185, 129, 0.15); color: var(--emerald); }
.badge-pending { background: rgba(244, 63, 94, 0.15); color: var(--rose); }

/* Modal */
.modal-overlay {
    position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.7);
    backdrop-filter: blur(4px); display: none; align-items: center; justify-content: center; z-index: 999;
}
.modal-overlay.active { display: flex; }
.modal { background: #1E293B; border: 1px solid var(--border); border-radius: 16px; padding: 28px; width: 480px; max-width: 90vw; }
"""


def get_ecommerce_js() -> str:
    return """// Client-Side Store and Cart Controller
const STORAGE_CART_KEY = "marlow_ecom_cart";

class StoreController {
    constructor() {
        this.cart = JSON.parse(localStorage.getItem(STORAGE_CART_KEY) || "[]");
        this.updateBadge();
    }

    saveCart() {
        localStorage.setItem(STORAGE_CART_KEY, JSON.stringify(this.cart));
        this.updateBadge();
    }

    addToCart(product) {
        const existing = this.cart.find(i => i.id === product.id);
        if (existing) {
            existing.qty += 1;
        } else {
            this.cart.push({ ...product, qty: 1 });
        }
        this.saveCart();
        alert(`Added "${product.name}" to cart!`);
    }

    removeFromCart(id) {
        this.cart = this.cart.filter(i => i.id !== id);
        this.saveCart();
        if (typeof renderCartTable === 'function') renderCartTable();
    }

    updateQty(id, delta) {
        const item = this.cart.find(i => i.id === id);
        if (item) {
            item.qty += delta;
            if (item.qty <= 0) {
                this.removeFromCart(id);
                return;
            }
        }
        this.saveCart();
        if (typeof renderCartTable === 'function') renderCartTable();
    }

    getCartTotal() {
        return this.cart.reduce((sum, item) => sum + (item.price * item.qty), 0);
    }

    updateBadge() {
        const badge = document.getElementById("cartCountBadge");
        if (badge) {
            const count = this.cart.reduce((s, i) => s + i.qty, 0);
            badge.innerText = count;
            badge.style.display = count > 0 ? "inline-block" : "none";
        }
    }
}

window.store = new StoreController();
"""


def get_ecommerce_pages(project_name: str, requirements_prompt: str) -> Dict[str, str]:
    """Generate all 5 multi-page storefront pages + CSS + JS."""
    title = project_name or "ShopCraft Modern Store"
    sidebar_index = _render_sidebar(title, "index.html")
    sidebar_products = _render_sidebar(title, "products.html")
    sidebar_cart = _render_sidebar(title, "cart.html")
    sidebar_orders = _render_sidebar(title, "orders.html")
    sidebar_admin = _render_sidebar(title, "admin.html")

    index_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Premium Digital Storefront</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_index}
    <main>
        <header>
            <div class="header-title">
                <h2>Featured Collections & New Drops</h2>
                <p>Curated everyday technical gear and artisanal lifestyle goods</p>
            </div>
            <div>
                <a href="cart.html" class="btn btn-outline">
                    🛒 Cart (<span id="cartCountBadge" style="color:var(--accent); font-weight:700;">0</span>)
                </a>
                <a href="products.html" class="btn btn-primary">Browse All Products &rarr;</a>
            </div>
        </header>

        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Active Catalog</div>
                <div class="kpi-val">6 Items</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Shipping Coverage</div>
                <div class="kpi-val">Worldwide</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Customer Satisfaction</div>
                <div class="kpi-val">99.4%</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Next Delivery Dispatch</div>
                <div class="kpi-val" style="color:var(--emerald);">Today</div>
            </div>
        </div>

        <h3 style="font-size:18px; margin-bottom:12px;">🔥 Trending This Season</h3>
        <div class="product-grid" id="trendingGrid"></div>
    </main>
    <script src="store.js"></script>
    <script>
        const TRENDING = [
            {{ id: 1, name: "UltraBoost Urban Runner", category: "Footwear", price: 149.99, desc: "High-responsive cloud cushion sole with breathable mesh upper.", img: "https://images.unsplash.com/photo-1542291026-7eec264c27ff" }},
            {{ id: 3, name: "Acoustic Pro ANC Headphones", category: "Audio", price: 199.00, desc: "Active noise cancellation with 40-hour battery life and spatial audio.", img: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e" }},
            {{ id: 5, name: "Titanium Chrono Field Watch", category: "Accessories", price: 289.00, desc: "Grade 5 titanium casing with sapphire crystal and automatic movement.", img: "https://images.unsplash.com/photo-1524805444758-089113d48a6d" }}
        ];
        function renderTrending() {{
            const grid = document.getElementById('trendingGrid');
            grid.innerHTML = TRENDING.map(p => `
                <div class="product-card">
                    <img class="product-img" src="${{p.img}}" alt="${{p.name}}" />
                    <div class="product-body">
                        <div class="product-cat">${{p.category}}</div>
                        <div class="product-name">${{p.name}}</div>
                        <div class="product-desc">${{p.desc}}</div>
                        <div class="product-footer">
                            <div class="product-price">$${{p.price.toFixed(2)}}</div>
                            <button class="btn btn-primary" onclick='window.store.addToCart(${{JSON.stringify(p)}})'>Add to Cart</button>
                        </div>
                    </div>
                </div>
            `).join('');
        }}
        renderTrending();
    </script>
</body>
</html>"""

    products_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Product Catalog</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_products}
    <main>
        <header>
            <div class="header-title">
                <h2>Complete Product Catalog</h2>
                <p>Filter by category, search by specs, and add items directly to cart</p>
            </div>
            <div>
                <a href="cart.html" class="btn btn-primary">Go to Cart &rarr;</a>
            </div>
        </header>

        <div style="display:flex; gap:12px; margin-bottom:20px; flex-wrap:wrap;">
            <input id="searchInput" placeholder="Search catalog..." style="padding:10px 14px; border-radius:10px; background:var(--card); border:1px solid var(--border); color:#fff; flex:1; min-width:240px;" oninput="applyFilters()" />
            <select id="catSelect" style="padding:10px 14px; border-radius:10px; background:var(--card); border:1px solid var(--border); color:#fff;" onchange="applyFilters()">
                <option value="All">All Categories</option>
                <option value="Footwear">Footwear</option>
                <option value="Audio">Audio</option>
                <option value="Accessories">Accessories</option>
                <option value="Apparel">Apparel</option>
                <option value="Home">Home</option>
            </select>
        </div>

        <div class="product-grid" id="catalogGrid"></div>
    </main>
    <script src="store.js"></script>
    <script>
        const ALL_PROD = [
            {{ id: 1, name: "UltraBoost Urban Runner", category: "Footwear", price: 149.99, desc: "High-responsive cloud cushion sole with breathable mesh upper.", img: "https://images.unsplash.com/photo-1542291026-7eec264c27ff" }},
            {{ id: 2, name: "Minimalist Matte Daypack", category: "Accessories", price: 119.50, desc: "Weather-resistant recycled canvas with dedicated 16-inch laptop pocket.", img: "https://images.unsplash.com/photo-1553062407-98eeb64c6a62" }},
            {{ id: 3, name: "Acoustic Pro ANC Headphones", category: "Audio", price: 199.00, desc: "Active noise cancellation with 40-hour battery life and spatial audio.", img: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e" }},
            {{ id: 4, name: "Ceramic Artisan Coffee Dripper", category: "Home", price: 34.00, desc: "Hand-glazed pour over cone for precision extraction.", img: "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd" }},
            {{ id: 5, name: "Titanium Chrono Field Watch", category: "Accessories", price: 289.00, desc: "Grade 5 titanium casing with sapphire crystal and automatic movement.", img: "https://images.unsplash.com/photo-1524805444758-089113d48a6d" }},
            {{ id: 6, name: "Heavyweight French Terry Hoodie", category: "Apparel", price: 89.00, desc: "100% organic loopback cotton with double-needle ribbed hems.", img: "https://images.unsplash.com/photo-1556905055-8f358a7a47b2" }}
        ];

        function applyFilters() {{
            const search = document.getElementById('searchInput').value.toLowerCase();
            const cat = document.getElementById('catSelect').value;
            const filtered = ALL_PROD.filter(p => {{
                const matchesCat = (cat === 'All' || p.category === cat);
                const matchesSearch = (p.name.toLowerCase().includes(search) || p.desc.toLowerCase().includes(search));
                return matchesCat && matchesSearch;
            }});
            const grid = document.getElementById('catalogGrid');
            grid.innerHTML = filtered.map(p => `
                <div class="product-card">
                    <img class="product-img" src="${{p.img}}" alt="${{p.name}}" />
                    <div class="product-body">
                        <div class="product-cat">${{p.category}}</div>
                        <div class="product-name">${{p.name}}</div>
                        <div class="product-desc">${{p.desc}}</div>
                        <div class="product-footer">
                            <div class="product-price">$${{p.price.toFixed(2)}}</div>
                            <button class="btn btn-primary" onclick='window.store.addToCart(${{JSON.stringify(p)}})'>Add to Cart</button>
                        </div>
                    </div>
                </div>
            `).join('');
        }}
        applyFilters();
    </script>
</body>
</html>"""

    cart_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Shopping Cart</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_cart}
    <main>
        <header>
            <div class="header-title">
                <h2>Shopping Cart & Checkout</h2>
                <p>Review items, adjust quantities, and complete your order</p>
            </div>
            <div>
                <a href="products.html" class="btn btn-outline">&larr; Continue Shopping</a>
            </div>
        </header>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Item</th>
                        <th>Price</th>
                        <th>Qty</th>
                        <th>Subtotal</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody id="cartTableBody"></tbody>
            </table>
            <div style="margin-top:20px; display:flex; justify-content:space-between; align-items:center; border-top:1px solid var(--border); padding-top:18px;">
                <div style="font-size:18px; font-weight:800;">
                    Total: <span id="cartTotalSum" style="color:var(--emerald);">$0.00</span>
                </div>
                <button class="btn btn-primary" onclick="openCheckoutModal()">Proceed to Checkout &rarr;</button>
            </div>
        </div>

        <div id="checkoutModal" class="modal-overlay">
            <div class="modal">
                <h3 style="margin-bottom:16px;">Complete Your Order</h3>
                <div style="display:flex; flex-direction:column; gap:12px;">
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Full Name</label><input id="custName" value="Alex Morgan" style="width:100%; padding:8px 12px; border-radius:8px; background:#0F172A; border:1px solid var(--border); color:#fff;" /></div>
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Email</label><input id="custEmail" value="alex@example.com" style="width:100%; padding:8px 12px; border-radius:8px; background:#0F172A; border:1px solid var(--border); color:#fff;" /></div>
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Shipping Address</label><input id="custAddress" value="123 Tech Way, Austin TX" style="width:100%; padding:8px 12px; border-radius:8px; background:#0F172A; border:1px solid var(--border); color:#fff;" /></div>
                    <div style="display:flex; gap:10px; margin-top:10px;">
                        <button class="btn btn-outline" style="flex:1;" onclick="document.getElementById('checkoutModal').classList.remove('active')">Cancel</button>
                        <button class="btn btn-primary" style="flex:1;" onclick="completeCheckout()">Pay &amp; Place Order</button>
                    </div>
                </div>
            </div>
        </div>
    </main>
    <script src="store.js"></script>
    <script>
        function renderCartTable() {{
            const tbody = document.getElementById('cartTableBody');
            const totalEl = document.getElementById('cartTotalSum');
            if (window.store.cart.length === 0) {{
                tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:30px; color:var(--text-muted);">Your cart is empty. <a href="products.html" style="color:var(--accent);">Browse products &rarr;</a></td></tr>';
                totalEl.innerText = '$0.00';
                return;
            }}
            tbody.innerHTML = window.store.cart.map(i => `
                <tr>
                    <td><strong>${{i.name}}</strong></td>
                    <td>$${{i.price.toFixed(2)}}</td>
                    <td>
                        <button class="btn btn-outline" style="padding:2px 8px;" onclick="window.store.updateQty(${{i.id}}, -1)">-</button>
                        <span style="margin:0 8px; font-weight:700;">${{i.qty}}</span>
                        <button class="btn btn-outline" style="padding:2px 8px;" onclick="window.store.updateQty(${{i.id}}, 1)">+</button>
                    </td>
                    <td style="font-weight:700; color:var(--emerald);">$${{(i.price * i.qty).toFixed(2)}}</td>
                    <td><button class="btn btn-outline" style="color:var(--rose); padding:4px 8px;" onclick="window.store.removeFromCart(${{i.id}})">Remove</button></td>
                </tr>
            `).join('');
            totalEl.innerText = '$' + window.store.getCartTotal().toFixed(2);
        }}
        function openCheckoutModal() {{
            if (window.store.cart.length === 0) return alert('Your cart is empty!');
            document.getElementById('checkoutModal').classList.add('active');
        }}
        function completeCheckout() {{
            const name = document.getElementById('custName').value;
            const email = document.getElementById('custEmail').value;
            const address = document.getElementById('custAddress').value;
            const total = window.store.getCartTotal();
            const orderId = 'ORD-' + Math.floor(10000 + Math.random() * 90000);
            
            // Save to orders in localStorage
            const orders = JSON.parse(localStorage.getItem('marlow_ecom_orders') || '[]');
            orders.unshift({{ id: orderId, name, email, address, total, date: new Date().toISOString().split('T')[0], status: 'Processing' }});
            localStorage.setItem('marlow_ecom_orders', JSON.stringify(orders));

            window.store.cart = [];
            window.store.saveCart();
            document.getElementById('checkoutModal').classList.remove('active');
            alert(`🎉 Order ${{orderId}} placed successfully! Check the Orders tab to track status.`);
            window.location.href = 'orders.html';
        }}
        renderCartTable();
    </script>
</body>
</html>"""

    orders_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Order Tracking</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_orders}
    <main>
        <header>
            <div class="header-title">
                <h2>Customer Orders &amp; Delivery Tracking</h2>
                <p>Track shipment milestones, carrier details, and fulfillment statuses</p>
            </div>
            <div>
                <a href="products.html" class="btn btn-primary">+ Place New Order</a>
            </div>
        </header>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Order ID</th>
                        <th>Customer</th>
                        <th>Total</th>
                        <th>Date</th>
                        <th>Status</th>
                        <th>Tracking</th>
                    </tr>
                </thead>
                <tbody id="ordersTableBody"></tbody>
            </table>
        </div>
    </main>
    <script src="store.js"></script>
    <script>
        const DEFAULT_ORDERS = [
            {{ id: "ORD-84920", name: "Sophia Vance", total: 149.99, date: "2026-11-14", status: "Shipped", trk: "TRK-93821092-US" }},
            {{ id: "ORD-71043", name: "Liam Thorne", total: 199.00, date: "2026-11-10", status: "Delivered", trk: "TRK-10928341-US" }}
        ];
        function renderOrders() {{
            const stored = JSON.parse(localStorage.getItem('marlow_ecom_orders') || '[]');
            const all = [...stored, ...DEFAULT_ORDERS];
            const tbody = document.getElementById('ordersTableBody');
            tbody.innerHTML = all.map(o => `
                <tr>
                    <td><strong>${{o.id}}</strong></td>
                    <td>${{o.name}}</td>
                    <td style="font-weight:700; color:var(--emerald);">$${{Number(o.total).toFixed(2)}}</td>
                    <td>${{o.date}}</td>
                    <td><span class="badge badge-${{o.status.toLowerCase()}}">${{o.status}}</span></td>
                    <td style="font-family:monospace; color:var(--accent);">${{o.trk || 'TRK-' + Math.floor(Math.random()*10000000)}}</td>
                </tr>
            `).join('');
        }}
        renderOrders();
    </script>
</body>
</html>"""

    admin_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Merchant Admin</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_admin}
    <main>
        <header>
            <div class="header-title">
                <h2>Inventory &amp; Product Administration</h2>
                <p>Manage product catalog, stock replenishment, and sales metrics</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="alert('Product added to catalog!')">+ Add New SKU</button>
            </div>
        </header>

        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Gross Merchandise Value</div>
                <div class="kpi-val" style="color:var(--emerald);">$348.99</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Active SKUs</div>
                <div class="kpi-val">6</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Inventory Units in Stock</div>
                <div class="kpi-val">125</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Fulfillment Rate</div>
                <div class="kpi-val">100%</div>
            </div>
        </div>

        <div class="table-card">
            <h3 style="font-size:16px; margin-bottom:14px;">Stock Inventory Levels</h3>
            <table>
                <thead>
                    <tr>
                        <th>Product SKU</th>
                        <th>Category</th>
                        <th>Unit Price</th>
                        <th>Units Available</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>UltraBoost Urban Runner</td><td>Footwear</td><td>$149.99</td><td>24</td><td><span class="badge badge-delivered">In Stock</span></td></tr>
                    <tr><td>Minimalist Matte Daypack</td><td>Accessories</td><td>$119.50</td><td>18</td><td><span class="badge badge-delivered">In Stock</span></td></tr>
                    <tr><td>Acoustic Pro ANC Headphones</td><td>Audio</td><td>$199.00</td><td>12</td><td><span class="badge badge-delivered">In Stock</span></td></tr>
                    <tr><td>Ceramic Artisan Coffee Dripper</td><td>Home</td><td>$34.00</td><td>35</td><td><span class="badge badge-delivered">In Stock</span></td></tr>
                    <tr><td>Titanium Chrono Field Watch</td><td>Accessories</td><td>$289.00</td><td>8</td><td><span class="badge badge-pending">Low Stock (8)</span></td></tr>
                    <tr><td>Heavyweight French Terry Hoodie</td><td>Apparel</td><td>$89.00</td><td>28</td><td><span class="badge badge-delivered">In Stock</span></td></tr>
                </tbody>
            </table>
        </div>
    </main>
    <script src="store.js"></script>
</body>
</html>"""

    return {
        "src/static/styles.css": get_ecommerce_css(),
        "src/static/store.js": get_ecommerce_js(),
        "src/static/index.html": index_html,
        "src/static/products.html": products_html,
        "src/static/cart.html": cart_html,
        "src/static/orders.html": orders_html,
        "src/static/admin.html": admin_html,
    }
