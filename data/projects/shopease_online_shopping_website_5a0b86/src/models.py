"""Pydantic entities and repository for E-Commerce Store."""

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
