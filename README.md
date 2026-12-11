# Inventory-Management-System
# ◈ StockPro: Inventory Management System

A desktop inventory management application written in Python with **Tkinter**. It uses an object-oriented design, JSON file storage and a dark "industrial" theme. Users can add, edit, delete, search, filter and sort products, watch a live dashboard of stock statistics, and get alerts when items run low.

The project is built from four small modules, each with one clear job. It needs no external libraries.

---

## Table of Contents

1. [Features](#features)
2. [Project Structure](#project-structure)
3. [Architecture Overview](#architecture-overview)
4. [File-by-File Documentation](#file-by-file-documentation)
5. [Data Model and Storage Format](#data-model-and-storage-format)
6. [Stock Status Rules](#stock-status-rules)
7. [Validation Rules](#validation-rules)
8. [Sample Data](#sample-data)
9. [Requirements and Installation](#requirements-and-installation)
10. [How to Run](#how-to-run)
11. [User Guide](#user-guide)
12. [Resetting or Customising Data](#resetting-or-customising-data)
13. [Known Limitations](#known-limitations)
14. [Roadmap](#roadmap)
15. [License](#license)

---

## Features

- **Full CRUD**: add, view, edit and delete inventory items
- **Auto-generated IDs** in the format `ITM0001`, `ITM0002`, …
- **Live search** by name, category, supplier or item ID (case-insensitive)
- **Filters** by category and by stock status
- **Seven sort options**: Name, Category, Qty ↑/↓, Price ↑/↓, Value ↓
- **Dashboard** with six live statistics (items, units, stock value, low stock, out of stock, categories)
- **Alerts panel** listing every item that is low or out of stock
- **Colour-coded table rows** by stock status
- **Input validation** with inline error messages in the dialog
- **Delete confirmation** before anything is removed
- **JSON persistence**: data is saved after every change and reloaded on startup
- **Demo data seeding** so the app opens with sample products on first run
- **Dark theme** with a status bar and item counter
- **Double-click a row** to edit it

---

## Project Structure

```
stockpro/
├── inventory_main.py         # GUI application and entry point
├── inventory_manager.py      # Business logic, CRUD, search, stats, persistence
├── inventory_item.py         # InventoryItem data model
├── inventory_seed_data.py    # Sample data loader for first launch
├── README.md
├── .gitignore
└── data/
    └── inventory.json        # Created automatically on first run
```

> **Important:** the modules import each other by file name (`from inventory_item import InventoryItem`, etc.). Keep the file names exactly as shown, and keep all four `.py` files in the same folder.

---

## Architecture Overview

StockPro separates the model, the logic and the interface:

```
┌──────────────────────────────────────────────────────────┐
│  inventory_main.py        (View / Controller)            │
│  StockProApp  ·  ItemDialog                              │
└───────────────┬───────────────────────┬──────────────────┘
                │ uses                  │ calls once at startup
                ▼                       ▼
┌───────────────────────────┐   ┌──────────────────────────┐
│ inventory_manager.py      │   │ inventory_seed_data.py   │
│ InventoryManager          │   │ seed_if_empty()          │
│ (logic + persistence)     │   │ SAMPLE_DATA              │
└───────────────┬───────────┘   └──────────────────────────┘
                │ creates / stores
                ▼
┌───────────────────────────┐
│ inventory_item.py         │
│ InventoryItem (model)     │
└───────────────────────────┘
                │ serialised to
                ▼
          data/inventory.json
```

**Startup flow**

1. `inventory_main.py` creates `StockProApp`.
2. `seed_if_empty()` writes sample data if `data/inventory.json` is missing or empty.
3. `InventoryManager()` loads the JSON file into `InventoryItem` objects.
4. The GUI builds its fonts, styles and layout, then fills the table and the dashboard.

**Save flow:** every add, update or delete in `InventoryManager` calls `save_data()`, so the file is always up to date. There is no separate "Save" button.

---

## File-by-File Documentation

### 1. `inventory_item.py`: the data model

Defines the `InventoryItem` class, which represents one product.

| Attribute | Type | Description |
|---|---|---|
| `item_id` | `str` | Unique ID such as `ITM0001` |
| `name` | `str` | Product name |
| `category` | `str` | Product category |
| `quantity` | `int` | Units currently in stock |
| `price` | `float` | Price per unit |
| `supplier` | `str` | Supplier name (optional, default `""`) |
| `min_stock` | `int` | Reorder threshold (default `10`) |
| `date_added` | `str` | `YYYY-MM-DD`, set when the item is created |
| `last_updated` | `str` | `YYYY-MM-DD HH:MM`, refreshed on every update |

| Method | Purpose |
|---|---|
| `update(**fields)` | Changes only the fields that are not `None`, converts types, refreshes `last_updated` |
| `stock_status()` | Returns `"out_of_stock"`, `"low"`, `"moderate"` or `"good"` (see [Stock Status Rules](#stock-status-rules)) |
| `total_value()` | Returns `quantity × price` |
| `to_dict()` | Converts the item to a dictionary for JSON storage |
| `from_dict(data)` | *Class method.* Rebuilds an item from a dictionary; missing optional fields get defaults |
| `__str__()` | Returns a one-line summary, e.g. `[ITM0001] Wireless Keyboard \| Qty: 45 \| Price: $29.99` |

### 2. `inventory_manager.py`: logic and persistence

Defines `InventoryManager`, the single point of access for all inventory operations. It keeps items in a dictionary (`item_id → InventoryItem`) and tracks `_next_id` for ID generation.

**Storage location:** `data/inventory.json`, resolved relative to the script file, so it works no matter which folder you launch from.

| Group | Method | Description |
|---|---|---|
| Persistence | `load_data()` | Reads the JSON file; on a corrupt file it falls back to an empty inventory |
| | `save_data()` | Creates the `data/` folder if needed and writes all items plus `next_id` |
| CRUD | `add_item(...)` | Validates, generates an ID, stores, saves. Returns `(success, message, item)` |
| | `update_item(item_id, ...)` | Validates, updates and saves. Returns `(success, message)` |
| | `delete_item(item_id)` | Removes and saves. Returns `(success, message)` |
| | `get_item(item_id)` | Returns the item or `None` |
| | `get_all_items()` | Returns a list of all items |
| Search / filter | `search(query)` | Case-insensitive match on name, category, supplier or ID |
| | `filter_by_category(category)` | Filters by exact category (`"All"` returns everything) |
| | `filter_by_status(status)` | Filters by stock status (`"All"` returns everything) |
| | `get_low_stock_items()` | Items that are `low` or `out_of_stock` |
| | `get_categories()` | Sorted list of unique categories in use |
| Statistics | `stats()` | Dictionary with `total_items`, `total_units`, `total_value`, `low_stock`, `out_of_stock`, `categories` |
| Helper | `_validate_inputs(...)` | Static method that returns an error string or `None` |

Methods that change data return a **`(success, message)`** pair. This keeps all user-facing wording in one place and lets the GUI show errors without needing `try/except`.

### 3. `inventory_seed_data.py`: demo data

- `SAMPLE_DATA`: a dictionary with `next_id: 13` and **12 sample products** across four categories.
- `seed_if_empty(data_file)`: creates the `data/` folder and writes `SAMPLE_DATA` **only if** the file does not exist or has size 0. Existing data is never overwritten.

### 4. `inventory_main.py`: the GUI and entry point

Contains two classes and the program entry point.

#### `StockProApp(tk.Tk)`: main window (1280×780, minimum 1100×680)

| Area | Contents |
|---|---|
| **Top bar** | App logo and title with an accent line below |
| **Sidebar (left)** | Six dashboard stat cards and a scrollable alerts panel |
| **Toolbar** | Search box (with placeholder), Category filter, Status filter, Sort dropdown, and the **+ Add Item / ✎ Edit / ✕ Delete / ↻ Refresh** buttons |
| **Table** | 10 columns: ID, Name, Category, Qty, Price, Total Value, Supplier, Min Stock, Status, Updated. It has vertical and horizontal scrollbars. |
| **Status bar** | Last action message on the left and "N items displayed" on the right |

Key methods: `_build_ui`, `_build_sidebar`, `_build_content`, `_get_sorted_filtered_items` (search, then category filter, then status filter, then sort), `_load_table`, `_update_stats`, `_update_alerts`, `_delete_selected`, `_open_add_dialog`, `_open_edit_dialog` and `_refresh`.

The table uses each item's ID as the Treeview row ID (`iid`). This means the selected row always maps back to the correct item, even when the table is filtered or sorted.

**Row colours**

| Status | Table row | Alerts panel |
|---|---|---|
| Good | Alternating dark slate rows | none |
| Moderate | Amber-brown | none |
| Low | Amber text | `▲` amber |
| Out of stock | Red text on dark red | `✕` red |

#### `ItemDialog(tk.Toplevel)`: add / edit form

A modal dialog, centred over the main window, with these fields:

| Field | Required | Widget |
|---|---|---|
| Item Name | Yes | Text entry |
| Category | Yes | Editable dropdown (Electronics, Furniture, Stationery, Health & Safety, Tools, Other) |
| Quantity | Yes | Text entry |
| Unit Price ($) | Yes | Text entry |
| Supplier | No | Text entry |
| Min Stock Level | No | Text entry |

In **edit mode** the fields are pre-filled from the selected item. Validation errors appear in red inside the dialog and the dialog stays open until the data is valid or the user cancels.

---

## Data Model and Storage Format

`data/inventory.json` is human-readable:

```json
{
  "next_id": 13,
  "items": [
    {
      "item_id": "ITM0001",
      "name": "Wireless Keyboard",
      "category": "Electronics",
      "quantity": 45,
      "price": 29.99,
      "supplier": "TechSupply Co.",
      "min_stock": 10,
      "date_added": "2025-01-15",
      "last_updated": "2025-06-01 09:00"
    }
  ]
}
```

`next_id` is saved so IDs are never reused, even after items are deleted.

---

## Stock Status Rules

Status is calculated from `quantity` and the item's own `min_stock`:

| Status | Condition |
|---|---|
| `out_of_stock` | `quantity == 0` |
| `low` | `0 < quantity ≤ min_stock` |
| `moderate` | `min_stock < quantity ≤ 2 × min_stock` |
| `good` | `quantity > 2 × min_stock` |

The **Low Stock** dashboard card counts only `low` items. **Out of Stock** counts only `out_of_stock` items. The **Alerts** panel lists both.

---

## Validation Rules

Applied by `InventoryManager._validate_inputs()` on every add and update:

| Field | Rule | Error message |
|---|---|---|
| Name | Must not be blank | "Item name cannot be empty." |
| Quantity | Whole number, ≥ 0 | "Quantity must be a whole number." / "Quantity cannot be negative." |
| Price | Valid number, ≥ 0 | "Price must be a valid number." / "Price cannot be negative." |
| Min stock | Whole number, ≥ 0 | "Minimum stock must be a whole number." / "Minimum stock cannot be negative." |

---

## Sample Data

On first launch the app loads 12 products. The dashboard will show approximately:

| Total Items | Total Units | Stock Value | Low Stock | Out of Stock | Categories |
|---|---|---|---|---|---|
| 12 | 334 | $16,629 | 3 | 1 | 4 |

| ID | Name | Category | Qty | Price | Min | Status |
|---|---|---|---|---|---|---|
| ITM0001 | Wireless Keyboard | Electronics | 45 | $29.99 | 10 | Good |
| ITM0002 | USB-C Hub | Electronics | 8 | $49.95 | 10 | Low |
| ITM0003 | Office Chair | Furniture | 12 | $249.00 | 5 | Good |
| ITM0004 | A4 Paper Ream | Stationery | 200 | $5.49 | 50 | Good |
| ITM0005 | Hand Sanitizer 500ml | Health & Safety | 3 | $8.99 | 20 | Low |
| ITM0006 | Standing Desk | Furniture | 6 | $399.00 | 3 | Moderate |
| ITM0007 | Ballpoint Pens (Box) | Stationery | 0 | $3.25 | 30 | Out of Stock |
| ITM0008 | Monitor 27" | Electronics | 18 | $319.99 | 5 | Good |
| ITM0009 | Fire Extinguisher | Health & Safety | 7 | $55.00 | 5 | Moderate |
| ITM0010 | Webcam HD 1080p | Electronics | 22 | $79.00 | 8 | Good |
| ITM0011 | Whiteboard A1 | Stationery | 9 | $34.50 | 5 | Moderate |
| ITM0012 | Ergonomic Mouse | Electronics | 4 | $44.99 | 10 | Low |

---

## Requirements and Installation

- **Python 3.8 or newer**
- **Tkinter**, which is included with the standard Python installers for Windows and macOS.
  On some Linux distributions install it separately:

  ```bash
  # Debian / Ubuntu
  sudo apt install python3-tk
  ```

No `pip install` is needed.

```bash
git clone https://github.com/<your-username>/stockpro-inventory.git
cd stockpro-inventory
```

---

## How to Run

```bash
python inventory_main.py
```

On first launch the `data/` folder and `inventory.json` are created automatically and filled with sample data.

---

## User Guide

| Task | How |
|---|---|
| **Add an item** | Click **+ Add Item**, fill in the form, click **Save Item** |
| **Edit an item** | Select a row and click **✎ Edit**, or **double-click** the row |
| **Delete an item** | Select a row, click **✕ Delete**, confirm the prompt |
| **Search** | Type in the search box. The table filters as you type. |
| **Filter** | Pick a Category and/or a Status from the dropdowns. Filters combine with search. |
| **Sort** | Choose an option in the **Sort by** dropdown |
| **Reload from disk** | Click **↻ Refresh** |
| **See what needs restocking** | Check the **⚠ ALERTS** panel in the sidebar |

---

## Resetting or Customising Data

- **Reset to demo data:** close the app and delete `data/inventory.json`. It is recreated with the sample data on next launch.
- **Start with an empty inventory:** replace the file contents with `{"next_id": 1, "items": []}`. A file of size 0 is re-seeded, but this valid empty structure is not.
- **Change categories:** edit the `CATEGORIES` list near the top of `inventory_main.py`.
- **Change colours:** edit the `C` dictionary (colour palette) in `inventory_main.py`.
- **Change the default minimum stock:** change `min_stock=10` in `InventoryItem.__init__` and `InventoryManager.add_item`.

---

## Known Limitations

- Currency is hard-coded as `$` in the GUI and in `InventoryItem.__str__`.
- `category` is marked as required in the form, but the manager does not reject a blank category.
- In edit mode, a blank name is not caught by validation (the existing name is substituted during the check), so the stored name can end up empty.
- **↻ Refresh** re-reads the file but does not clear the in-memory items first, so an item removed from the JSON file outside the app stays visible until restart.
- If `inventory.json` is corrupted, the app silently starts with an empty inventory, and the next save overwrites the file.
- Unused code: `import json` in `inventory_item.py`, `SAMPLE_DATA` imported in `inventory_main.py`, and a duplicate `DATA_FILE` definition in both `inventory_main.py` and `inventory_manager.py`.
- Single-user and local only. There is no login, audit history or multi-user support.
- No automated tests.

---

## Roadmap

- [ ] Configurable currency symbol
- [ ] Require a category in the manager, and reject blank names on edit
- [ ] Export / import CSV
- [ ] Stock-in / stock-out history log
- [ ] Clickable column headers for sorting
- [ ] Unit tests for `InventoryItem` and `InventoryManager`
- [ ] Backup of the JSON file before overwriting
- [ ] Switch to SQLite for larger inventories

---

## Author

Your Name: https://github.com/Adnang005
