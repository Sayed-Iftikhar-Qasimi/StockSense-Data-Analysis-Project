"""StockSense screens. Run with: streamlit run app.py"""
from datetime import date

import pandas as pd
import streamlit as st

import analytics
import charts
import rules
import storage
import ui
from inventory import Inventory
from sales import load_sales, record_sale


def done(message):
    """Remember a success message, then refresh the page."""
    st.session_state["message"] = message
    st.rerun()


def dashboard(inventory, sales):
    products = inventory.products
    saved = storage.load_settings()["expiry_warning_days"]
    days = st.sidebar.number_input("Expiry warning (days)", 1, 365, saved)
    if days != saved:
        storage.save_settings({"expiry_warning_days": days})
    alerts = rules.get_alerts(products, sales, days)

    ui.stat_cards([
        ("Products", len(products), "#2563A8"),
        ("Stock value", f"{analytics.inventory_value(products):,.0f}", "#0F766E"),
        ("Revenue", f"{sales['revenue'].sum():,.0f}", "#2F855A"),
        ("Alerts", len(alerts), "#C2413B"),
    ])
    st.subheader("Alerts")
    if not alerts:
        st.success("No problems found.")
    columns = st.columns(3)
    for column, level in zip(columns, ["error", "warning", "info"]):
        with column:
            for alert_level, text in alerts:
                if alert_level == level:
                    ui.alert_card(level, text)


def product_fields(p, key):
    """Input boxes shared by the Add and Update screens."""
    name = st.text_input("Name", p.get("name", ""), key=f"{key}name")
    category = st.text_input("Category", p.get("category", ""), key=f"{key}cat")
    quantity = st.number_input("Quantity", 0, value=int(p.get("quantity", 0)), key=f"{key}qty")
    minimum = st.number_input("Minimum stock", 0, value=int(p.get("min_stock", 5)), key=f"{key}min")
    buy = st.number_input("Purchase price", 0.0, value=float(p.get("buy_price", 0)), key=f"{key}buy")
    sell = st.number_input("Selling price", 0.0, value=float(p.get("sell_price", 0)), key=f"{key}sell")

    old = p.get("expiry_date", "")
    has_expiry = st.checkbox("Has expiry date", bool(old), key=f"{key}has")
    start = date.fromisoformat(old) if old else date.today()
    expiry = st.date_input("Expiry date (if ticked)", start, key=f"{key}exp")

    return {"name": name.strip(), "category": category.strip() or "Other",
            "quantity": quantity, "min_stock": minimum,
            "buy_price": buy, "sell_price": sell,
            "expiry_date": str(expiry) if has_expiry else ""}


def products_page(inventory):
    products = inventory.products
    left, right = st.columns([2, 1])
    search = left.text_input("Search by name or ID")
    category = right.selectbox("Category", ["All"] + sorted(products["category"].unique()))
    text = products["name"].astype(str) + " " + products["id"].astype(str)
    shown = products[text.str.contains(search, case=False, regex=False)]
    if category != "All":
        shown = shown[shown["category"] == category]
    if shown.empty:
        st.info("No products found.")
    else:
        ui.product_cards(shown, str(date.today()))
    with st.expander("Table view"):
        st.dataframe(shown, hide_index=True)

    st.subheader("Manage products")
    add_tab, update_tab, delete_tab = st.tabs(["Add", "Update", "Delete"])

    with add_tab:
        product_id = st.text_input("Product ID").strip()
        fields = product_fields({}, "add")
        if st.button("Add product"):
            try:
                inventory.add({"id": product_id, **fields})
                done("Product added.")
            except ValueError as error:
                st.error(str(error))

    ids = inventory.products["id"].tolist()
    if not ids:
        return

    with update_tab:
        chosen = st.selectbox("Product ID to update", ids)
        current = inventory.products[inventory.products["id"] == chosen].iloc[0]
        changes = product_fields(current, f"up{chosen}")
        if st.button("Save changes"):
            if changes["name"]:
                inventory.update(chosen, changes)
                done("Product updated.")
            else:
                st.error("Name is required.")

    with delete_tab:
        chosen = st.selectbox("Product ID to delete", ids)
        sure = st.checkbox("Yes, I am sure")
        if st.button("Delete") and sure:
            inventory.delete(chosen)
            done("Product deleted.")


def sales_page(inventory, sales):
    products = inventory.products
    if products.empty:
        st.info("Add a product first.")
        return
    names = dict(zip(products["id"], products["name"]))
    product_id = st.selectbox("Product", list(names),
                              format_func=lambda i: f"{i} - {names[i]}")
    quantity = st.number_input("Quantity sold", 1)
    sale_date = st.date_input("Date", date.today(), max_value=date.today())
    if st.button("Record sale"):
        try:
            record_sale(inventory, product_id, quantity, sale_date)
            done("Sale recorded.")
        except ValueError as error:
            st.error(str(error))
    st.dataframe(sales)


def analysis_page(inventory, sales):
    products = inventory.products
    if sales.empty:
        st.info("Record a sale to see the sales analysis.")
    else:
        revenue, profit = sales["revenue"].sum(), sales["profit"].sum()
        margin = 100 * profit / revenue if revenue else 0
        ui.stat_cards([
            ("Units sold", int(sales["quantity"].sum()), "#2563A8"),
            ("Revenue", f"{revenue:,.0f}", "#0F766E"),
            ("Profit", f"{profit:,.0f}", "#2F855A"),
            ("Profit margin", f"{margin:.1f}%", "#D97706"),
        ])
        best = analytics.best_sellers(sales)
        by_category = analytics.revenue_by(sales, "category")
        if revenue:
            st.success(f"Top seller: {best.index[0]}. Strongest category: {by_category.idxmax()}.")
        left, right = st.columns(2)
        left.pyplot(charts.best_seller_chart(best))
        if revenue:
            right.pyplot(charts.category_chart(by_category))
        st.pyplot(charts.trend_chart(analytics.revenue_by(sales, "date")))
    if not products.empty:
        st.pyplot(charts.stock_chart(products))
        st.subheader("Slow-moving products (under 5 sold in 30 days)")
        st.dataframe(analytics.slow_movers(products, sales), hide_index=True)


def check_import(table):
    """Make sure an uploaded file is safe to use."""
    missing = set(storage.PRODUCT_COLUMNS) - set(table.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    table = table[storage.PRODUCT_COLUMNS].copy()
    table["expiry_date"] = table["expiry_date"].fillna("")
    if table.isna().any().any():
        raise ValueError("Some values are empty.")
    if table["id"].duplicated().any():
        raise ValueError("Duplicate IDs found.")
    for column in ["quantity", "min_stock", "buy_price", "sell_price"]:
        table[column] = pd.to_numeric(table[column])
        if (table[column] < 0).any():
            raise ValueError(f"{column} cannot be negative.")
    for value in table["expiry_date"]:
        if value:
            date.fromisoformat(value)  # must be YYYY-MM-DD
    return table.astype({"quantity": int, "min_stock": int,
                         "buy_price": float, "sell_price": float})


def data_page(inventory, sales):
    products = inventory.products
    st.download_button("Products (CSV)", products.to_csv(index=False), "products.csv")
    st.download_button("Products (JSON)", products.to_json(orient="records", indent=2), "products.json")
    st.download_button("Sales (CSV)", sales.to_csv(index=False), "sales.csv")

    file = st.file_uploader("Import products CSV (replaces current list)", type="csv")
    if file and st.button("Import"):
        try:
            table = check_import(pd.read_csv(file, dtype=storage.TEXT_COLUMNS))
            storage.save_table(table, storage.PRODUCTS_FILE)
            done("Products imported.")
        except ValueError as error:
            st.error(str(error))


st.set_page_config(page_title="StockSense", page_icon="📦", layout="wide")
ui.setup()
page = st.sidebar.radio("Menu", ["Dashboard", "Products", "Sales", "Analysis", "Data"])
if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

inventory = Inventory()
sales = load_sales()

if page == "Dashboard":
    dashboard(inventory, sales)
elif page == "Products":
    products_page(inventory)
elif page == "Sales":
    sales_page(inventory, sales)
elif page == "Analysis":
    analysis_page(inventory, sales)
else:
    data_page(inventory, sales)
