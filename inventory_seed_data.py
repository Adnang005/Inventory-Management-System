"""
Seed demo data so the app launches with sample inventory.
Only runs if data file is empty / missing.
"""

import json, os

SAMPLE_DATA = {
    "next_id": 13,
    "items": [
        {"item_id": "ITM0001", "name": "Wireless Keyboard", "category": "Electronics",
         "quantity": 45, "price": 29.99, "supplier": "TechSupply Co.", "min_stock": 10,
         "date_added": "2025-01-15", "last_updated": "2025-06-01 09:00"},
        {"item_id": "ITM0002", "name": "USB-C Hub", "category": "Electronics",
         "quantity": 8, "price": 49.95, "supplier": "TechSupply Co.", "min_stock": 10,
         "date_added": "2025-02-10", "last_updated": "2025-06-03 14:22"},
        {"item_id": "ITM0003", "name": "Office Chair", "category": "Furniture",
         "quantity": 12, "price": 249.00, "supplier": "ComfortWorks Ltd.", "min_stock": 5,
         "date_added": "2025-01-20", "last_updated": "2025-05-28 11:00"},
        {"item_id": "ITM0004", "name": "A4 Paper Ream", "category": "Stationery",
         "quantity": 200, "price": 5.49, "supplier": "OfficeBase", "min_stock": 50,
         "date_added": "2025-03-01", "last_updated": "2025-06-05 08:30"},
        {"item_id": "ITM0005", "name": "Hand Sanitizer 500ml", "category": "Health & Safety",
         "quantity": 3, "price": 8.99, "supplier": "CleanStock", "min_stock": 20,
         "date_added": "2025-04-10", "last_updated": "2025-06-07 16:45"},
        {"item_id": "ITM0006", "name": "Standing Desk", "category": "Furniture",
         "quantity": 6, "price": 399.00, "supplier": "ComfortWorks Ltd.", "min_stock": 3,
         "date_added": "2025-02-20", "last_updated": "2025-06-02 13:00"},
        {"item_id": "ITM0007", "name": "Ballpoint Pens (Box)", "category": "Stationery",
         "quantity": 0, "price": 3.25, "supplier": "OfficeBase", "min_stock": 30,
         "date_added": "2025-01-05", "last_updated": "2025-06-08 10:15"},
        {"item_id": "ITM0008", "name": "Monitor 27\"", "category": "Electronics",
         "quantity": 18, "price": 319.99, "supplier": "TechSupply Co.", "min_stock": 5,
         "date_added": "2025-03-15", "last_updated": "2025-06-01 12:00"},
        {"item_id": "ITM0009", "name": "Fire Extinguisher", "category": "Health & Safety",
         "quantity": 7, "price": 55.00, "supplier": "SafetyFirst Inc.", "min_stock": 5,
         "date_added": "2025-01-28", "last_updated": "2025-05-15 09:00"},
        {"item_id": "ITM0010", "name": "Webcam HD 1080p", "category": "Electronics",
         "quantity": 22, "price": 79.00, "supplier": "TechSupply Co.", "min_stock": 8,
         "date_added": "2025-04-01", "last_updated": "2025-06-04 15:30"},
        {"item_id": "ITM0011", "name": "Whiteboard A1", "category": "Stationery",
         "quantity": 9, "price": 34.50, "supplier": "OfficeBase", "min_stock": 5,
         "date_added": "2025-02-14", "last_updated": "2025-06-06 11:00"},
        {"item_id": "ITM0012", "name": "Ergonomic Mouse", "category": "Electronics",
         "quantity": 4, "price": 44.99, "supplier": "TechSupply Co.", "min_stock": 10,
         "date_added": "2025-05-01", "last_updated": "2025-06-09 09:45"},
    ]
}


def seed_if_empty(data_file):
    os.makedirs(os.path.dirname(data_file), exist_ok=True)
    if not os.path.exists(data_file) or os.path.getsize(data_file) == 0:
        with open(data_file, "w") as f:
            json.dump(SAMPLE_DATA, f, indent=2)
