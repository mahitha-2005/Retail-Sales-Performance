"""Stages 1–3: validate sales, build model, verify filters, create offline report."""
from pathlib import Path
import base64
import csv
import io
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
REGIONS = ["North", "South", "West"]


def load_model():
    sales = pd.read_csv(ROOT / "Sales.csv", dtype={"sale_id": str, "product_id": str})
    products = pd.read_csv(ROOT / "Products.csv", dtype=str)
    assert list(sales.columns) == ["sale_id", "product_id", "date", "region", "price"]
    assert list(products.columns) == ["product_id", "product_name", "category"]
    assert len(sales) >= 30 and not sales.isna().any().any() and not products.isna().any().any()
    assert sales.sale_id.is_unique and products.product_id.is_unique
    assert sales.product_id.isin(products.product_id).all()
    assert sales.region.isin(REGIONS).all()
    assert pd.api.types.is_numeric_dtype(sales.price) and (sales.price > 0).all()
    sales["date"] = pd.to_datetime(sales.date, format="%Y-%m-%d", errors="raise")
    period = f"{sales.date.min():%Y-%m-%d} to {sales.date.max():%Y-%m-%d}"
    (OUT / "01_validation.txt").write_text(
        f"PASS: {len(sales)} sales; {len(products)} unique product keys; positive numeric price; valid dates and foreign keys.\n"
        f"Grain: one row per single-unit sale, identified by sale_id.\nPeriod: {period}.\n"
        "Revenue definition: sum of sale price in INR (one unit per sale).\n", encoding="utf-8")
    model = sales.merge(products, on="product_id", how="left", validate="many_to_one")
    assert len(model) == len(sales) and model.sale_id.is_unique
    model.to_csv(OUT / "02_sales_model.csv", index=False)
    return model, period


def measures(frame):
    revenue = float(frame.price.sum())
    count = int(len(frame))
    return {"revenue": revenue, "count": count, "average": revenue / count if count else None}


def verify(model):
    # Independent manual arithmetic from the input CSV using Python, not the merged model.
    with (ROOT / "Sales.csv").open(newline="") as f:
        raw = list(csv.DictReader(f))
    with (ROOT / "Products.csv").open(newline="") as f:
        category = {r["product_id"]: r["category"] for r in csv.DictReader(f)}
    cases = [
        ("North only", model.region.eq("North"), lambda r: r["region"] == "North"),
        ("South + Electronics", model.region.eq("South") & model.category.eq("Electronics"),
         lambda r: r["region"] == "South" and category[r["product_id"]] == "Electronics"),
        ("All sales", pd.Series(True, index=model.index), lambda r: True),
        ("Empty selection", model.region.eq("No region"), lambda r: False),
    ]
    rows = []
    for label, mask, condition in cases:
        prices = [float(r["price"]) for r in raw if condition(r)]
        expected = {"revenue": sum(prices), "count": len(prices),
                    "average": sum(prices)/len(prices) if prices else None}
        actual = measures(model[mask])
        assert actual == expected, (label, actual, expected)
        rows.append({"filter": label, **actual, "manual_revenue": expected["revenue"],
                     "manual_count": expected["count"], "manual_average": expected["average"], "status": "PASS"})
    pd.DataFrame(rows).to_csv(OUT / "03_filter_checks.csv", index=False)


def chart_images(frame):
    """Pre-render observed-only charts for each region; HTML switches them locally."""
    category = frame.groupby("category").price.sum().sort_values(ascending=True)
    months = frame.assign(month=frame.date.dt.to_period("M").astype(str)).groupby("month").price.sum()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.spines.left": False,
                         "axes.spines.bottom": False, "axes.labelcolor": "#526579",
                         "xtick.color": "#526579", "ytick.color": "#526579"})
    images = []
    for kind in ["category", "trend"]:
        fig, ax = plt.subplots(figsize=(7.2, 3.25), dpi=130)
        if kind == "category":
            bars = ax.barh(category.index, category.values, color=["#73a8b0", "#166d78"][:len(category)])
            ax.bar_label(bars, labels=[f"{x:,.0f}" for x in category.values], padding=6, fontsize=10)
            ax.set_xlim(0, max(category.values)*1.25)
            ax.set_xlabel("Revenue (INR)")
            ax.grid(axis="x", alpha=.15)
        else:
            ax.plot(months.index, months.values, color="#166d78", marker="o", linewidth=2.5)
            ax.fill_between(range(len(months)), months.values, color="#d5ebed", alpha=.7)
            ax.set_ylim(0, max(months.values)*1.22)
            ax.set_ylabel("Revenue (INR)")
            ax.grid(axis="y", alpha=.2)
            for i, v in enumerate(months.values):
                ax.annotate(f"{v:,.0f}", (i,v), xytext=(0,8), textcoords="offset points", ha="center", fontsize=9)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        images.append("data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode())
    return images


def build_report(model, period):
    views = {}
    for region in ["All regions", *REGIONS]:
        frame = model if region == "All regions" else model[model.region == region]
        c, t = chart_images(frame)
        views[region] = {**measures(frame), "category": c, "trend": t}
    # Keep summary data small and separate from embedded chart images.
    pd.DataFrame([{"region": k, **{m: v[m] for m in ("revenue","count","average")}}
                  for k,v in views.items()]).to_csv(OUT / "04_region_summary.csv", index=False)
    template = (ROOT / "dashboard_template.html").read_text(encoding="utf-8")
    page = template.replace("__PERIOD__", period).replace("__DATA__", json.dumps(views))
    (ROOT / "Retail_Report.html").write_text(page, encoding="utf-8")
    print(f"Validated {len(model)} sale rows; all filter checks passed.")
    print("Observed-only dashboard: Retail_Report.html")


if __name__ == "__main__":
    model, period = load_model()
    verify(model)
    build_report(model, period)
