"""FastAPI application core services and routes."""

from typing import List
from fastapi import FastAPI, HTTPException
from src.models import Item, ItemCreate, db

app = FastAPI(title="Inventory Microservice", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok", "service": "inventory"}


@app.get("/items", response_model=List[Item])
def get_items():
    return db.list_all()


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    item = db.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate):
    return db.create(payload)


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    success = db.delete(item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "deleted", "id": item_id}
