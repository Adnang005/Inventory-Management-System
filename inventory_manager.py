"""
Inventory Manager
Handles all CRUD operations, data persistence, and business logic.
"""

import json
import os
from inventory_item import InventoryItem


DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "inventory.json")


class InventoryManager:
    """Central manager for all inventory operations."""

    def __init__(self):
        self.items = {}         # item_id -> InventoryItem
        self._next_id = 1
        self.load_data()

    # ── Data Persistence ──────────────────────────────────────────────────────

    def load_data(self):
        """Load inventory from JSON file on startup."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    data = json.load(f)
                for record in data.get("items", []):
                    item = InventoryItem.from_dict(record)
                    self.items[item.item_id] = item
                self._next_id = data.get("next_id", 1)
            except (json.JSONDecodeError, KeyError):
                self.items = {}
                self._next_id = 1

    def save_data(self):
        """Persist inventory to JSON file."""
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        data = {
            "next_id": self._next_id,
            "items": [item.to_dict() for item in self.items.values()],
        }
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)

    # ── CRUD Operations ───────────────────────────────────────────────────────

    def add_item(self, name, category, quantity, price, supplier="", min_stock=10):
        """Add a new inventory item. Returns (success, message, item)."""
        # Validation
        error = self._validate_inputs(name, quantity, price, min_stock)
        if error:
            return False, error, None

        item_id = f"ITM{self._next_id:04d}"
        item = InventoryItem(item_id, name.strip(), category.strip(),
                             quantity, price, supplier.strip(), min_stock)
        self.items[item_id] = item
        self._next_id += 1
        self.save_data()
        return True, f"Item '{name}' added successfully.", item

    def update_item(self, item_id, name=None, category=None, quantity=None,
                    price=None, supplier=None, min_stock=None):
        """Update an existing item. Returns (success, message)."""
        if item_id not in self.items:
            return False, f"Item '{item_id}' not found."

        error = self._validate_inputs(
            name or self.items[item_id].name,
            quantity if quantity is not None else self.items[item_id].quantity,
            price if price is not None else self.items[item_id].price,
            min_stock if min_stock is not None else self.items[item_id].min_stock,
        )
        if error:
            return False, error

        self.items[item_id].update(name, category, quantity, price, supplier, min_stock)
        self.save_data()
        return True, f"Item '{item_id}' updated successfully."

    def delete_item(self, item_id):
        """Delete an item. Returns (success, message)."""
        if item_id not in self.items:
            return False, f"Item '{item_id}' not found."
        name = self.items[item_id].name
        del self.items[item_id]
        self.save_data()
        return True, f"Item '{name}' deleted."

    def get_item(self, item_id):
        """Return item by ID or None."""
        return self.items.get(item_id)

    def get_all_items(self):
        """Return list of all items."""
        return list(self.items.values())

    # ── Search & Filter ───────────────────────────────────────────────────────

    def search(self, query):
        """Search by name, category, supplier, or ID (case-insensitive)."""
        q = query.lower().strip()
        return [
            item for item in self.items.values()
            if q in item.name.lower()
            or q in item.category.lower()
            or q in item.supplier.lower()
            or q in item.item_id.lower()
        ]

    def filter_by_category(self, category):
        """Return items matching a category."""
        if category == "All":
            return self.get_all_items()
        return [i for i in self.items.values() if i.category == category]

    def filter_by_status(self, status):
        """Return items matching stock status."""
        if status == "All":
            return self.get_all_items()
        return [i for i in self.items.values() if i.stock_status() == status]

    def get_low_stock_items(self):
        """Return items at or below minimum stock."""
        return [i for i in self.items.values() if i.stock_status() in ("low", "out_of_stock")]

    def get_categories(self):
        """Return sorted unique categories."""
        return sorted(set(i.category for i in self.items.values()))

    # ── Statistics ────────────────────────────────────────────────────────────

    def stats(self):
        """Return summary statistics dict."""
        items = list(self.items.values())
        if not items:
            return {"total_items": 0, "total_value": 0.0, "low_stock": 0, "out_of_stock": 0, "categories": 0}
        return {
            "total_items": len(items),
            "total_value": sum(i.total_value() for i in items),
            "total_units": sum(i.quantity for i in items),
            "low_stock": sum(1 for i in items if i.stock_status() == "low"),
            "out_of_stock": sum(1 for i in items if i.stock_status() == "out_of_stock"),
            "categories": len(set(i.category for i in items)),
        }

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _validate_inputs(name, quantity, price, min_stock):
        """Return error string or None if valid."""
        if not str(name).strip():
            return "Item name cannot be empty."
        try:
            qty = int(quantity)
            if qty < 0:
                return "Quantity cannot be negative."
        except (ValueError, TypeError):
            return "Quantity must be a whole number."
        try:
            p = float(price)
            if p < 0:
                return "Price cannot be negative."
        except (ValueError, TypeError):
            return "Price must be a valid number."
        try:
            ms = int(min_stock)
            if ms < 0:
                return "Minimum stock cannot be negative."
        except (ValueError, TypeError):
            return "Minimum stock must be a whole number."
        return None
