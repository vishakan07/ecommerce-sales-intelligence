"""Customer analytics and Pareto analysis."""

from __future__ import annotations

import pandas as pd
import numpy as np


def customer_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Per-customer spending metrics."""
    g = (
        df.groupby(["customer_id", "customer_name"], as_index=False)
        .agg(
            total_spending=("total_revenue", "sum"),
            order_count=("order_id", "nunique"),
            avg_order_value=("total_revenue", "mean"),
            total_quantity=("quantity", "sum"),
            first_purchase=("order_date", "min"),
            last_purchase=("order_date", "max"),
        )
    )
    g["total_spending"] = g["total_spending"].round(2)
    g["avg_order_value"] = g["avg_order_value"].round(2)
    total = g["total_spending"].sum()
    g["revenue_contribution_pct"] = (
        (g["total_spending"] / total * 100) if total else pd.Series(0.0, index=g.index)
    ).round(4)
    g = g.sort_values(["total_spending", "order_count"], ascending=False).reset_index(drop=True)
    g["customer_rank"] = range(1, len(g) + 1)
    return g


def top_n_customers(metrics: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return metrics.head(n).copy()


def pareto_analysis(metrics: pd.DataFrame) -> dict:
    """Calculate top 10% customer revenue contribution and cumulative curve data."""
    if metrics.empty:
        return {
            "top_10pct_count": 0,
            "total_customers": 0,
            "top_10pct_revenue": 0.0,
            "total_revenue": 0.0,
            "top_10pct_revenue_share_pct": 0.0,
            "cumulative": pd.DataFrame(),
        }

    ordered = metrics.sort_values("total_spending", ascending=False).reset_index(drop=True).copy()
    total_customers = len(ordered)
    top_n = max(1, int(np.ceil(total_customers * 0.10)))
    total_revenue = float(ordered["total_spending"].sum())
    top_revenue = float(ordered.head(top_n)["total_spending"].sum())
    share_pct = (top_revenue / total_revenue * 100) if total_revenue else 0.0

    # cumulative curve
    ordered["cum_revenue"] = ordered["total_spending"].cumsum()
    ordered["cum_revenue_pct"] = (ordered["cum_revenue"] / total_revenue * 100) if total_revenue else 0.0
    ordered["cum_customer_pct"] = ((ordered.index + 1) / total_customers * 100)

    return {
        "top_10pct_count": int(top_n),
        "total_customers": int(total_customers),
        "top_10pct_revenue": round(top_revenue, 2),
        "total_revenue": round(total_revenue, 2),
        "top_10pct_revenue_share_pct": round(float(share_pct), 2),
        "cumulative": ordered[["customer_id", "customer_name", "total_spending", "cum_revenue_pct", "cum_customer_pct"]],
    }


def customer_summary(metrics: pd.DataFrame, pareto: dict) -> dict:
    if metrics.empty:
        return {}
    top_spender = metrics.iloc[0]
    most_frequent = metrics.sort_values(["order_count", "total_spending"], ascending=False).iloc[0]
    return {
        "highest_spending_customer": str(top_spender["customer_name"]),
        "highest_spending_customer_id": str(top_spender["customer_id"]),
        "highest_spending_amount": float(top_spender["total_spending"]),
        "most_frequent_customer": str(most_frequent["customer_name"]),
        "most_frequent_customer_id": str(most_frequent["customer_id"]),
        "most_frequent_orders": int(most_frequent["order_count"]),
        "average_customer_spending": round(float(metrics["total_spending"].mean()), 2),
        "median_customer_spending": round(float(metrics["total_spending"].median()), 2),
        "top_10pct_count": pareto.get("top_10pct_count", 0),
        "top_10pct_revenue_share_pct": pareto.get("top_10pct_revenue_share_pct", 0.0),
    }
