"""Create demo data. Run once."""
from datetime import date, timedelta

import storage
from inventory import Inventory
from sales import record_sale


def days_from_now(n):
    return str(date.today() + timedelta(days=n))


inventory = Inventory()
if not inventory.products.empty:
    raise SystemExit("Data already exists. Delete the data folder first.")

rows = [  # id, name, category, quantity, min_stock, buy, sell, expiry
    ["P1", "Milk", "Dairy", 40, 10, 150.0, 180.0, days_from_now(5)],
    ["P2", "Bread", "Bakery", 12, 10, 80.0, 100.0, days_from_now(3)],
    ["P3", "Rice 1kg", "Grocery", 60, 15, 250.0, 300.0, ""],
    ["P4", "Yogurt", "Dairy", 20, 5, 90.0, 120.0, days_from_now(20)],
]
for row in rows:
    inventory.add(dict(zip(storage.PRODUCT_COLUMNS, row)))

for product_id, quantity, days_ago in [("P1", 6, 3), ("P2", 4, 2), ("P3", 12, 1)]:
    record_sale(inventory, product_id, quantity, date.today() - timedelta(days=days_ago))
print("Sample data created.")
