"""Sales trend analysis module."""

from __future__ import annotations

import pandas as pd


def compute_kpis(df: pd.DataFrame) -> dict:
    total_revenue = float(df["total_revenue"].sum())
    total_orders = int(df["order_id"].nunique())
    total_customers = int(df["customer_id"].nunique())
    aov = float(total_revenue / total_orders) if total_orders else 0.0
    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "total_customers": total_customers,
        "average_order_value": round(aov, 4),
    }


def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly revenue, order count, and AOV."""
    g = (
        df.groupby("year_month", as_index=False)
        .agg(
            monthly_revenue=("total_revenue", "sum"),
            monthly_orders=("order_id", "nunique"),
            monthly_customers=("customer_id", "nunique"),
        )
        .sort_values("year_month")
    )
    g["monthly_revenue"] = g["monthly_revenue"].round(2)
    g["monthly_aov"] = (g["monthly_revenue"] / g["monthly_orders"].replace(0, pd.NA)).astype(float).round(2)
    g["mom_growth_pct"] = (g["monthly_revenue"].pct_change() * 100).round(2)
    # fill first month NaN with 0 for display convenience but keep meaning
    return g


def monthly_growth_summary(monthly: pd.DataFrame) -> dict:
    if monthly.empty:
        return {}
    valid_growth = monthly.dropna(subset=["mom_growth_pct"])
    best_month_row = monthly.loc[monthly["monthly_revenue"].idxmax()]
    worst_month_row = monthly.loc[monthly["monthly_revenue"].idxmin()]
    summary = {
        "best_month": str(best_month_row["year_month"]),
        "best_month_revenue": float(best_month_row["monthly_revenue"]),
        "worst_month": str(worst_month_row["year_month"]),
        "worst_month_revenue": float(worst_month_row["monthly_revenue"]),
    }
    if not valid_growth.empty:
        avg_growth = valid_growth["mom_growth_pct"].mean()
        max_growth_row = valid_growth.loc[valid_growth["mom_growth_pct"].idxmax()]
        min_growth_row = valid_growth.loc[valid_growth["mom_growth_pct"].idxmin()]
        summary.update(
            {
                "average_mom_growth_pct": round(float(avg_growth), 2),
                "highest_growth_month": str(max_growth_row["year_month"]),
                "highest_growth_pct": float(max_growth_row["mom_growth_pct"]),
                "lowest_growth_month": str(min_growth_row["year_month"]),
                "lowest_growth_pct": float(min_growth_row["mom_growth_pct"]),
            }
        )
    # overall growth (last vs first)
    if len(monthly) >= 2:
        first = float(monthly.iloc[0]["monthly_revenue"])
        last = float(monthly.iloc[-1]["monthly_revenue"])
        overall = ((last - first) / first * 100) if first else 0.0
        summary["overall_growth_pct"] = round(float(overall), 2)
    return summary


def yearly_sales(df: pd.DataFrame) -> pd.DataFrame:
    g = (
        df.groupby("year", as_index=False)
        .agg(
            yearly_revenue=("total_revenue", "sum"),
            yearly_orders=("order_id", "nunique"),
            yearly_customers=("customer_id", "nunique"),
        )
        .sort_values("year")
    )
    g["yearly_revenue"] = g["yearly_revenue"].round(2)
    g["yearly_aov"] = (g["yearly_revenue"] / g["yearly_orders"].replace(0, pd.NA)).astype(float).round(2)
    return g


def overall_growth_pct(monthly: pd.DataFrame) -> float:
    """Latest month MoM growth for KPI card; fallback to overall."""
    if monthly.empty:
        return 0.0
    valid = monthly.dropna(subset=["mom_growth_pct"])
    if not valid.empty:
        return float(valid.iloc[-1]["mom_growth_pct"])
    return 0.0
