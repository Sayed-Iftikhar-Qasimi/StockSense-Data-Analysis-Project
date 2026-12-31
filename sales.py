"""Record sales."""
import storage


def load_sales():
    return storage.load_table(storage.SALES_FILE, storage.SALE_COLUMNS)


def record_sale(inventory, product_id, quantity, sale_date):
    products = inventory.products
    product = products[products["id"] == product_id].iloc[0]

    if quantity <= 0:
        raise ValueError("Quantity must be more than zero.")
    if quantity > product["quantity"]:
        raise ValueError("Not enough stock.")
    if product["expiry_date"] and product["expiry_date"] < str(sale_date):
        raise ValueError("This product is expired and cannot be sold.")

    sales = load_sales()
    sales.loc[len(sales)] = [
        str(sale_date), product_id, product["name"], product["category"],
        quantity,
        quantity * product["sell_price"],
        quantity * (product["sell_price"] - product["buy_price"]),
    ]
    storage.save_table(sales, storage.SALES_FILE)
    inventory.update(product_id, {"quantity": product["quantity"] - quantity})
