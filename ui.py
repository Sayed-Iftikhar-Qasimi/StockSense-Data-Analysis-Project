"""Colors and cards used to style the screens."""
from html import escape

import streamlit as st

COLORS = {"error": "#C2413B", "warning": "#D97706", "info": "#2563A8", "ok": "#2F855A"}
TITLES = {"error": "Urgent", "warning": "Attention", "info": "Suggestion"}
ICONS = {"error": "🚨", "warning": "⚠️", "info": "💡"}

CSS = """<style>
.hero{background:linear-gradient(120deg,#0B4F4A,#0F766E);color:#fff;padding:22px 26px;border-radius:16px;margin-bottom:18px}
.hero b{font-size:30px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px;margin-bottom:14px}
.card{background:#fff;color:#17323B;border-radius:14px;padding:16px;border-top:5px solid;box-shadow:0 3px 10px #17323b14}
.big{font-size:28px;font-weight:700}
.alert{background:#fff;color:#17323B;border-left:6px solid;border-radius:10px;padding:12px 16px;margin-bottom:10px;box-shadow:0 2px 8px #17323b12}
.badge{display:inline-block;color:#fff;border-radius:20px;padding:2px 10px;font-size:12px}
.bar{background:#E3EAE8;border-radius:6px;height:8px;margin:8px 0}
.bar div{height:8px;border-radius:6px}
</style>"""


def setup():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown('<div class="hero"><b>📦 StockSense</b><br>Smart inventory, sales '
                'analysis and waste prevention</div>', unsafe_allow_html=True)


def stat_cards(items):
    """items is a list of (label, value, color)."""
    cards = "".join(f'<div class="card" style="border-color:{color}">{label}'
                    f'<div class="big">{value}</div></div>' for label, value, color in items)
    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)


def alert_card(level, text):
    st.markdown(f'<div class="alert" style="border-color:{COLORS[level]}">{ICONS[level]} '
                f'<b style="color:{COLORS[level]}">{TITLES[level]}</b><br>{escape(text)}</div>',
                unsafe_allow_html=True)


def product_cards(products, today):
    cards = ""
    for _, p in products.iterrows():
        expiry = p["expiry_date"]
        if expiry and expiry < today:
            status, level = "Expired", "error"
        elif p["quantity"] == 0:
            status, level = "Out of stock", "error"
        elif p["quantity"] < p["min_stock"]:
            status, level = "Low stock", "warning"
        else:
            status, level = "In stock", "ok"
        color = COLORS[level]
        fill = min(100, 100 * p["quantity"] / max(p["min_stock"] * 3, 1))
        cards += (f'<div class="card" style="border-color:{color}">'
                  f'<span class="badge" style="background:{color}">{status}</span><br>'
                  f'<b>{escape(str(p["name"]))}</b><br><small>{escape(str(p["id"]))} | '
                  f'{escape(str(p["category"]))}</small><div class="big">{p["quantity"]} units</div>'
                  f'<div class="bar"><div style="width:{fill}%;background:{color}"></div></div>'
                  f'Price: {p["sell_price"]:,.0f}<br><small>Expiry: {expiry or "none"}</small></div>')
    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)
