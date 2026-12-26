"""Optional RFM customer segmentation (additional feature, not replacing Pareto)."""

from __future__ import annotations

import pandas as pd


def build_rfm(df: pd.DataFrame, snapshot_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Build Recency, Frequency, Monetary table per customer."""
    work = df.copy()
    work["order_date"] = pd.to_datetime(work["order_date"], errors="coerce")
    work = work.dropna(subset=["order_date"])
    if work.empty:
        return pd.DataFrame(columns=["customer_id", "customer_name", "recency_days", "frequency", "monetary", "r_score", "f_score", "m_score", "rfm_score", "segment"])

    ref = snapshot_date if snapshot_date is not None else work["order_date"].max() + pd.Timedelta(days=1)
    rfm = work.groupby(["customer_id", "customer_name"], as_index=False).agg(
        last_purchase=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("total_revenue", "sum"),
    )
    rfm["recency_days"] = (ref - rfm["last_purchase"]).dt.days.astype(int)
    rfm["monetary"] = rfm["monetary"].round(2)

    # Quintile-based scores. Lower recency is better, so reverse for R.
    def quintile(series: pd.Series, reverse: bool = False) -> pd.Series:
        try:
            ranks = pd.qcut(series.rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
        except ValueError:
            ranks = pd.Series(3, index=series.index)
        scores = ranks.astype(int)
        return (6 - scores) if reverse else scores

    rfm["r_score"] = quintile(rfm["recency_days"], reverse=True)
    rfm["f_score"] = quintile(rfm["frequency"])
    rfm["m_score"] = quintile(rfm["monetary"])
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    rfm["segment"] = rfm.apply(_assign_segment, axis=1)
    return rfm.sort_values(["monetary", "frequency"], ascending=False).reset_index(drop=True)


def _assign_segment(row: pd.Series) -> str:
    r, f, m = int(row["r_score"]), int(row["f_score"]), int(row["m_score"])
    if m >= 4 and f >= 4 and r >= 3:
        return "High-Value Customers"
    if f >= 4 and m >= 3:
        return "Loyal Customers"
    if r >= 4 and f >= 3:
        return "Potential Loyalists"
    if r >= 4:
        return "New Customers"
    if r <= 2 and (f <= 2 or m <= 2):
        return "At-Risk Customers"
    return "Regular Customers"


SEGMENT_ORDER = [
    "High-Value Customers",
    "Loyal Customers",
    "Potential Loyalists",
    "New Customers",
    "Regular Customers",
    "At-Risk Customers",
]


def segment_summary(rfm: pd.DataFrame) -> pd.DataFrame:
    if rfm.empty:
        return pd.DataFrame(columns=["segment", "customer_count", "total_revenue", "revenue_share_pct", "avg_recency_days", "avg_frequency"])
    total = float(rfm["monetary"].sum())
    g = (
        rfm.groupby("segment", as_index=False)
        .agg(
            customer_count=("customer_id", "nunique"),
            total_revenue=("monetary", "sum"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
        )
    )
    g["total_revenue"] = g["total_revenue"].round(2)
    g["revenue_share_pct"] = ((g["total_revenue"] / total * 100) if total else 0.0).round(2)
    g["avg_recency_days"] = g["avg_recency_days"].round(1)
    g["avg_frequency"] = g["avg_frequency"].round(2)
    g["_order"] = g["segment"].apply(lambda s: SEGMENT_ORDER.index(s) if s in SEGMENT_ORDER else 99)
    g = g.sort_values("_order").drop(columns="_order").reset_index(drop=True)
    return g
