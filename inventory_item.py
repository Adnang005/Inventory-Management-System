"""
Inventory Item Model
Handles data structure and operations for inventory items.
"""

import json
from datetime import datetime


class InventoryItem:
    """Represents a single inventory product/item."""

    def __init__(self, item_id, name, category, quantity, price, supplier="", min_stock=10):
        self.item_id = item_id
        self.name = name
        self.category = category
        self.quantity = int(quantity)
        self.price = float(price)
        self.supplier = supplier
        self.min_stock = int(min_stock)
        self.date_added = datetime.now().strftime("%Y-%m-%d")
        self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")

    def update(self, name=None, category=None, quantity=None, price=None, supplier=None, min_stock=None):
        """Update item fields."""
        if name is not None:
            self.name = name
        if category is not None:
            self.category = category
        if quantity is not None:
            self.quantity = int(quantity)
        if price is not None:
            self.price = float(price)
        if supplier is not None:
            self.supplier = supplier
        if min_stock is not None:
            self.min_stock = int(min_stock)
        self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")

    def stock_status(self):
        """Return stock status: critical, low, or good."""
        if self.quantity == 0:
            return "out_of_stock"
        elif self.quantity <= self.min_stock:
            return "low"
        elif self.quantity <= self.min_stock * 2:
            return "moderate"
        return "good"

    def total_value(self):
        """Return total stock value."""
        return self.quantity * self.price

    def to_dict(self):
        """Serialize to dictionary for JSON storage."""
        return {
            "item_id": self.item_id,
            "name": self.name,
            "category": self.category,
            "quantity": self.quantity,
            "price": self.price,
            "supplier": self.supplier,
            "min_stock": self.min_stock,
            "date_added": self.date_added,
            "last_updated": self.last_updated,
        }

    @classmethod
    def from_dict(cls, data):
        """Deserialize from dictionary."""
        item = cls(
            item_id=data["item_id"],
            name=data["name"],
            category=data["category"],
            quantity=data["quantity"],
            price=data["price"],
            supplier=data.get("supplier", ""),
            min_stock=data.get("min_stock", 10),
        )
        item.date_added = data.get("date_added", datetime.now().strftime("%Y-%m-%d"))
        item.last_updated = data.get("last_updated", datetime.now().strftime("%Y-%m-%d %H:%M"))
        return item

    def __str__(self):
        return f"[{self.item_id}] {self.name} | Qty: {self.quantity} | Price: ${self.price:.2f}"
