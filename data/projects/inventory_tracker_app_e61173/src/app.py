"""FastAPI Backend Server for Inventory Tracker App."""

from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.models import store, InventoryItem, InventoryItemCreate

app = FastAPI(
    title="Inventory Tracker App Service",
    description="Automated API service for Inventory Tracker App (dynamic mode)",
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
    return {"status": "healthy", "service": "Inventory Tracker App", "mode": "dynamic"}


@app.get("/api/records", response_model=List[InventoryItem])
def list_records(category: Optional[str] = Query(None), search: Optional[str] = Query(None)):
    return store.list_items(category=category, search=search)


@app.get("/api/records/{item_id}", response_model=InventoryItem)
def get_record(item_id: int):
    item = store.get_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")
    return item


@app.post("/api/records", response_model=InventoryItem, status_code=201)
def create_record(payload: InventoryItemCreate):
    return store.add_item(payload)


@app.get("/api/stats")
def get_stats():
    return store.get_stats()


static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True)
