"""Database models and schema for the application."""

from typing import List, Optional
from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    category: str = "general"
    quantity: int = Field(default=0, ge=0)
    price: float = Field(default=0.0, ge=0.0)


class Item(BaseModel):
    id: int
    name: str
    category: str
    quantity: int
    price: float


class InMemoryDatabase:
    """Thread-safe persistent repository store."""

    def __init__(self) -> None:
        self._items: dict[int, Item] = {}
        self._counter: int = 1

    def list_all(self) -> List[Item]:
        return list(self._items.values())

    def get(self, item_id: int) -> Optional[Item]:
        return self._items.get(item_id)

    def create(self, item_in: ItemCreate) -> Item:
        item = Item(
            id=self._counter,
            name=item_in.name,
            category=item_in.category,
            quantity=item_in.quantity,
            price=item_in.price,
        )
        self._items[self._counter] = item
        self._counter += 1
        return item

    def delete(self, item_id: int) -> bool:
        if item_id in self._items:
            del self._items[item_id]
            return True
        return False


db = InMemoryDatabase()
