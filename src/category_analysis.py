"""Category performance analysis."""

from __future__ import annotations

import pandas as pd


def category_performance(df: pd.DataFrame) -> pd.DataFrame:
    total_revenue_all = float(df["total_revenue"].sum())
    g = (
        df.groupby("category", as_index=False)
        .agg(
            total_revenue=("total_revenue", "sum"),
            average_revenue=("total_revenue", "mean"),
            order_count=("order_id", "nunique"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values("total_revenue", ascending=False)
        .reset_index(drop=True)
    )
    g["total_revenue"] = g["total_revenue"].round(2)
    g["average_revenue"] = g["average_revenue"].round(2)
    g["revenue_contribution_pct"] = (
        (g["total_revenue"] / total_revenue_all * 100) if total_revenue_all else pd.Series(0.0, index=g.index)
    ).round(2)
    g["category_rank"] = range(1, len(g) + 1)
    return g


def monthly_category_pivot(df: pd.DataFrame) -> pd.DataFrame:
    """Month x Category revenue pivot table."""
    pivot = pd.pivot_table(
        df,
        values="total_revenue",
        index="year_month",
        columns="category",
        aggfunc="sum",
        fill_value=0.0,
    ).round(2)
    pivot = pivot.sort_index()
    pivot.index.name = "year_month"
    return pivot


def category_summary(perf: pd.DataFrame) -> dict:
    if perf.empty:
        return {}
    top = perf.iloc[0]
    bottom = perf.iloc[-1]
    return {
        "top_category": str(top["category"]),
        "top_category_revenue": float(top["total_revenue"]),
        "top_category_share_pct": float(top["revenue_contribution_pct"]),
        "bottom_category": str(bottom["category"]),
        "bottom_category_revenue": float(bottom["total_revenue"]),
        "bottom_category_share_pct": float(bottom["revenue_contribution_pct"]),
    }
