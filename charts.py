"""Draw styled Matplotlib graphs."""
from matplotlib.figure import Figure

TEAL, AMBER, INK = "#0F766E", "#D97706", "#17323B"
PALETTE = [TEAL, AMBER, "#2563A8", "#C2413B", "#7C5CBF", "#2F855A"]


def new_chart(title):
    figure = Figure(figsize=(7, 4), layout="constrained")
    axis = figure.subplots()
    axis.set_title(title, loc="left", fontsize=14, fontweight="bold", color=INK)
    axis.spines[["top", "right"]].set_visible(False)
    return figure, axis


def best_seller_chart(data):
    figure, axis = new_chart("Best sellers (units)")
    bars = axis.barh(data.index.astype(str), data.values.astype(float), color=TEAL)
    axis.bar_label(bars, padding=4)
    axis.invert_yaxis()
    return figure


def category_chart(data):
    figure, axis = new_chart("Revenue by category")
    axis.pie(data.values.astype(float), labels=data.index, colors=PALETTE,
             autopct="%1.0f%%", pctdistance=0.8, wedgeprops={"width": 0.4})
    return figure


def trend_chart(data):
    figure, axis = new_chart("Revenue over time")
    days, values = list(data.index), data.values.astype(float)
    axis.plot(days, values, color=TEAL, linewidth=3, marker="o")
    axis.fill_between(days, values, color=TEAL, alpha=0.15)
    axis.set_ylim(bottom=0)
    axis.tick_params(axis="x", rotation=45)
    return figure


def stock_chart(products):
    figure, axis = new_chart("Current stock and minimum level")
    spots = range(len(products))
    colors = [AMBER if q < m else TEAL
              for q, m in zip(products["quantity"], products["min_stock"])]
    axis.bar(spots, products["quantity"].astype(float), color=colors, label="Stock")
    axis.scatter(spots, products["min_stock"].astype(float), marker="_", s=500,
                 linewidths=3, color="#C2413B", label="Minimum", zorder=3)
    axis.set_xticks(spots, products["name"], rotation=45, ha="right")
    axis.legend(frameon=False)
    return figure
