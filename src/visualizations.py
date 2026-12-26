"""Matplotlib chart helpers for PDF reports (saved to visualizations/)."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

sns.set_theme(style="whitegrid")
plt.rcParams["font.size"] = 9
plt.rcParams["axes.titlesize"] = 11
plt.rcParams["axes.titleweight"] = "bold"


def _save(fig, path: str | Path | None = None) -> BytesIO | Path:
    if path is None:
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=160, bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        return buf
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return out


def chart_monthly_revenue(monthly, path=None):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(monthly["year_month"], monthly["monthly_revenue"], marker="o", color="#1f77b4", linewidth=2)
    ax.set_title("Monthly Revenue Trend")
    ax.set_ylabel("Revenue ($)")
    ax.set_xlabel("Month")
    ax.tick_params(axis="x", rotation=45)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:,.0f}k"))
    fig.tight_layout()
    return _save(fig, path)


def chart_mom_growth(monthly, path=None):
    m = monthly.dropna(subset=["mom_growth_pct"])
    fig, ax = plt.subplots(figsize=(8, 3.0))
    if not m.empty:
        colors = ["#2ca02c" if v >= 0 else "#d62728" for v in m["mom_growth_pct"]]
        ax.bar(m["year_month"], m["mom_growth_pct"], color=colors)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Month-over-Month Revenue Growth (%)")
    ax.set_ylabel("Growth (%)")
    ax.set_xlabel("Month")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    return _save(fig, path)


def chart_category_revenue(cat_perf, path=None):
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.barh(cat_perf["category"][::-1], cat_perf["total_revenue"][::-1], color="#2b5c8a")
    ax.set_title("Total Revenue by Category")
    ax.set_xlabel("Revenue ($)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:,.0f}k"))
    for i, v in enumerate(cat_perf["total_revenue"][::-1]):
        ax.text(v, i, f" ${v:,.0f}", va="center", fontsize=8)
    fig.tight_layout()
    return _save(fig, path)


def chart_category_pie(cat_perf, path=None):
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    ax.pie(
        cat_perf["total_revenue"],
        labels=cat_perf["category"],
        autopct="%1.1f%%",
        startangle=90,
        colors=sns.color_palette("Set2", len(cat_perf)),
    )
    ax.set_title("Revenue Contribution by Category")
    fig.tight_layout()
    return _save(fig, path)


def chart_category_heatmap(pivot, path=None):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    sns.heatmap(pivot, annot=False, cmap="YlGnBu", fmt=".0f", ax=ax, cbar_kws={"label": "Revenue ($)"})
    ax.set_title("Monthly Revenue Heatmap by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Year-Month")
    fig.tight_layout()
    return _save(fig, path)


def chart_top_customers(top10, path=None):
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.barh(top10["customer_name"][::-1], top10["total_spending"][::-1], color="#6a4c93")
    ax.set_title("Top 10 Customers by Spending")
    ax.set_xlabel("Total Spending ($)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:,.0f}k"))
    fig.tight_layout()
    return _save(fig, path)


def chart_pareto(cumulative, path=None):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    x = cumulative["cum_customer_pct"].values
    y = cumulative["cum_revenue_pct"].values
    ax.plot(x, y, color="#1f77b4", linewidth=2, label="Cumulative revenue %")
    ax.axhline(80, color="#d62728", linestyle="--", linewidth=1, label="80% reference")
    ax.axvline(10, color="#2ca02c", linestyle=":", linewidth=1.2, label="Top 10% customers")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 102)
    ax.set_xlabel("Cumulative % of Customers (ranked by spend)")
    ax.set_ylabel("Cumulative % of Revenue")
    ax.set_title("Pareto Curve — Customer Revenue Concentration")
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    return _save(fig, path)


def chart_customer_distribution(cust_metrics, path=None):
    fig, ax = plt.subplots(figsize=(7, 3.0))
    ax.hist(cust_metrics["total_spending"], bins=35, color="#4c72b0", edgecolor="white")
    ax.axvline(cust_metrics["total_spending"].mean(), color="#d62728", linestyle="--", label="Mean")
    ax.set_title("Customer Spending Distribution")
    ax.set_xlabel("Total Spending ($)")
    ax.set_ylabel("Number of Customers")
    ax.legend()
    fig.tight_layout()
    return _save(fig, path)


def chart_segment_revenue(seg_summary, path=None):
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    ax.bar(seg_summary["segment"], seg_summary["total_revenue"], color="#55a868")
    ax.set_title("Revenue by RFM Segment (Optional Analysis)")
    ax.set_ylabel("Revenue ($)")
    ax.tick_params(axis="x", rotation=25)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:,.0f}k"))
    fig.tight_layout()
    return _save(fig, path)


def generate_all_charts(results: dict, output_dir: str = "visualizations") -> dict[str, Path]:
    paths = {}
    specs = [
        ("monthly_revenue.png", chart_monthly_revenue, results["monthly"]),
        ("mom_growth.png", chart_mom_growth, results["monthly"]),
        ("category_revenue.png", chart_category_revenue, results["category_performance"]),
        ("category_contribution.png", chart_category_pie, results["category_performance"]),
        ("category_heatmap.png", chart_category_heatmap, results["category_pivot"]),
        ("top_customers.png", chart_top_customers, results["top10_customers"]),
        ("pareto_curve.png", chart_pareto, results["pareto"]["cumulative"]),
        ("customer_distribution.png", chart_customer_distribution, results["customer_metrics"]),
        ("rfm_segment_revenue.png", chart_segment_revenue, results["segment_summary"]),
    ]
    for filename, fn, arg in specs:
        p = ROOT / output_dir / filename
        fn(arg, p)
        paths[filename] = p
    return paths
