"""Feature engineering for sales analytics."""

from __future__ import annotations

import pandas as pd


def add_date_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract calendar features from order_date."""
    out = df.copy()
    dt = pd.to_datetime(out["order_date"], errors="coerce")
    out["year"] = dt.dt.year.astype("Int64")
    out["month"] = dt.dt.month.astype("Int64")
    out["month_name"] = dt.dt.month_name()
    out["quarter"] = dt.dt.quarter.astype("Int64")
    out["weekday"] = dt.dt.day_name()
    out["day"] = dt.dt.day.astype("Int64")
    out["year_month"] = dt.dt.to_period("M").astype(str)
    out["week"] = dt.dt.isocalendar().week.astype("Int64")
    return out


def add_revenue_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure revenue-related fields are present and consistent."""
    out = df.copy()
    out["quantity"] = pd.to_numeric(out["quantity"], errors="coerce").fillna(0).astype(int)
    out["unit_price"] = pd.to_numeric(out["unit_price"], errors="coerce").fillna(0.0)
    # Total Revenue = Quantity × Unit Price (explicit requirement)
    out["total_revenue"] = (out["quantity"] * out["unit_price"]).round(2)
    # keep 'amount' aligned for compatibility
    out["amount"] = out["total_revenue"]
    return out


def add_customer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add per-customer aggregate features (joined back to rows)."""
    out = df.copy()
    grp = out.groupby("customer_id", dropna=False).agg(
        customer_total_spending=("total_revenue", "sum"),
        customer_order_count=("order_id", "nunique"),
        customer_avg_spending=("total_revenue", "mean"),
    ).reset_index()
    grp["customer_total_spending"] = grp["customer_total_spending"].round(2)
    grp["customer_avg_spending"] = grp["customer_avg_spending"].round(2)
    out = out.merge(grp, on="customer_id", how="left")
    return out


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Full feature engineering pipeline."""
    out = add_revenue_features(df)
    out = add_date_features(out)
    out = add_customer_features(out)
    # convenience: average order value at row level not meaningful; provide global metric via analysis
    return out
