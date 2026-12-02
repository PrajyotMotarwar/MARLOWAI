"""Pydantic schemas and in-memory persistence for Inventory Tracker App."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class InventoryItemCreate(BaseModel):
    title: str = Field(..., min_length=2)
    category: str = "General"
    status: str = "Active"
    priority: str = "High"
    notes: Optional[str] = ""
    value: float = Field(default=100.0, ge=0.0)


class InventoryItem(InventoryItemCreate):
    id: int
    created_at: int = Field(default_factory=lambda: int(time.time()))


INITIAL_SEED = [
    {"id": 1, "title": "Priority Alpha Deployment", "category": "Core Operations", "status": "Active", "priority": "High", "notes": "Primary deliverable verified and operational.", "value": 450.0},
    {"id": 2, "title": "System Integration Protocol", "category": "Architecture", "status": "Completed", "priority": "Medium", "notes": "Telemetry channels synchronized.", "value": 320.0},
    {"id": 3, "title": "Performance Optimization Pass", "category": "Engineering", "status": "Pending", "priority": "Urgent", "notes": "Audit latency budgets.", "value": 180.0},
]


class UniversalStore:
    def __init__(self):
        self.items: List[InventoryItem] = [InventoryItem(**item) for item in INITIAL_SEED]

    def list_items(self, category: Optional[str] = None, search: Optional[str] = None) -> List[InventoryItem]:
        res = self.items
        if category and category.lower() != "all":
            res = [i for i in res if i.category.lower() == category.lower()]
        if search:
            q = search.lower().strip()
            res = [i for i in res if q in i.title.lower() or q in i.notes.lower()]
        return res

    def get_item(self, item_id: int) -> Optional[InventoryItem]:
        for i in self.items:
            if i.id == item_id:
                return i
        return None

    def add_item(self, payload: InventoryItemCreate) -> InventoryItem:
        next_id = max([i.id for i in self.items], default=0) + 1
        new_item = InventoryItem(id=next_id, **payload.model_dump())
        self.items.append(new_item)
        return new_item

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.items)
        active = sum(1 for i in self.items if i.status.lower() == "active")
        total_val = sum(i.value for i in self.items)
        return {
            "total_records": total,
            "active_count": active,
            "total_value": round(total_val, 2),
            "categories": sorted(list({i.category for i in self.items})),
        }


store = UniversalStore()
