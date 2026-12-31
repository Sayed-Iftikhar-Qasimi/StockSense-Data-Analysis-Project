"""Read and save all data."""
import json
from pathlib import Path

import pandas as pd

DATA_FOLDER = Path(__file__).parent / "data"
PRODUCTS_FILE = DATA_FOLDER / "products.csv"
SALES_FILE = DATA_FOLDER / "sales.csv"
SETTINGS_FILE = DATA_FOLDER / "settings.json"

PRODUCT_COLUMNS = ["id", "name", "category", "quantity", "min_stock",
                   "buy_price", "sell_price", "expiry_date"]
SALE_COLUMNS = ["date", "product_id", "name", "category",
                "quantity", "revenue", "profit"]
TEXT_COLUMNS = {"id": str, "product_id": str, "name": str,
                "category": str, "expiry_date": str, "date": str}


def load_table(path, columns):
    """Read a CSV file. Return an empty table if it does not exist."""
    if not path.exists():
        return pd.DataFrame(columns=columns)
    table = pd.read_csv(path, dtype=TEXT_COLUMNS)
    for column in ["buy_price", "sell_price", "revenue", "profit"]:
        if column in table:
            table[column] = table[column].astype(float)
    if "expiry_date" in table:
        table["expiry_date"] = table["expiry_date"].fillna("")
    return table


def save_table(table, path):
    DATA_FOLDER.mkdir(exist_ok=True)
    table.to_csv(path, index=False)


def load_settings():
    if not SETTINGS_FILE.exists():
        return {"expiry_warning_days": 30}
    return json.loads(SETTINGS_FILE.read_text())


def save_settings(settings):
    DATA_FOLDER.mkdir(exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2))
