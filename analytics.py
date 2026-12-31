"""Calculations for the dashboard and analysis screens."""
import numpy as np

from rules import sold_recently


def inventory_value(products):
    return float(np.sum(products["quantity"].to_numpy()
                        * products["buy_price"].to_numpy()))


def best_sellers(sales, top=5):
    totals = sales.groupby("name")["quantity"].sum()
    return totals.sort_values(ascending=False).head(top)


def slow_movers(products, sales, limit=5):
    """Products that sold fewer than `limit` units in the last 30 days."""
    table = products[["id", "name", "quantity"]].copy()
    table["sold_30_days"] = [sold_recently(sales, i) for i in table["id"]]
    return table[table["sold_30_days"] < limit]


def revenue_by(sales, column):
    return sales.groupby(column)["revenue"].sum()
