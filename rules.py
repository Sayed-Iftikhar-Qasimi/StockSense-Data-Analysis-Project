"""Rule-based reasoning: simple IF rules that raise alerts."""
from datetime import date, timedelta


def sold_recently(sales, product_id, days=30):
    start = str(date.today() - timedelta(days=days))
    recent = sales[(sales["product_id"] == product_id) & (sales["date"] > start)]
    return recent["quantity"].sum()


def get_alerts(products, sales, warning_days):
    alerts = []
    for _, p in products.iterrows():
        name, quantity = p["name"], p["quantity"]

        if quantity == 0:
            alerts.append(("error", f"{name} is out of stock."))
            continue
        if quantity < p["min_stock"]:
            alerts.append(("warning", f"{name} is low ({quantity} left). Restock."))

        if not p["expiry_date"]:
            continue
        days_left = (date.fromisoformat(p["expiry_date"]) - date.today()).days

        if days_left < 0:
            alerts.append(("error", f"{name} has expired. Remove it."))
        elif days_left <= warning_days:
            alerts.append(("warning", f"{name} expires in {days_left} days."))
            expected = sold_recently(sales, p["id"]) / 30 * days_left
            if expected < quantity:
                alerts.append(("info", f"About {round(quantity - expected)} units of "
                                       f"{name} may be wasted. Consider a discount."))
    return alerts
