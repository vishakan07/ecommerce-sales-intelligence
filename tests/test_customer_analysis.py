"""Tests for customer analytics, Pareto, RFM, recommendations and reports."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from config import REQUIRED_COLUMNS, SYNTHETIC_DATA_NOTE
from src.analysis_pipeline import run_analysis
from src.customer_analysis import customer_metrics, customer_summary, pareto_analysis, top_n_customers
from src.feature_engineering import engineer_features
from src.recommendation_engine import generate_recommendations
from src.report_generator import generate_business_brief, generate_detailed_report
from src.rfm_analysis import build_rfm, segment_summary


@pytest.fixture
def cust_df():
    # 10 customers; C1 and C2 dominate
    rows = []
    for i in range(1, 11):
        cid = f"C{i}"
        rows.append({
            "order_id": f"O{i}",
            "order_date": "2024-06-01",
            "customer_id": cid,
            "customer_name": f"Cust{i}",
            "category": "Books",
            "product_name": "Book",
            "quantity": 1,
            "unit_price": 1000.0 if i <= 1 else (500.0 if i == 2 else 10.0),
            "amount": 0.0,
            "payment_method": "UPI",
            "region": "North",
        })
    return engineer_features(pd.DataFrame(rows))


def test_customer_metrics(cust_df):
    m = customer_metrics(cust_df)
    assert len(m) == 10
    assert m.iloc[0]["customer_id"] == "C1"
    assert m.iloc[0]["total_spending"] == pytest.approx(1000.0)
    assert m.iloc[0]["revenue_contribution_pct"] == pytest.approx(1000 / 1580 * 100, abs=0.01)
    assert m["customer_rank"].tolist() == list(range(1, 11))
    assert len(top_n_customers(m, 3)) == 3


def test_pareto_top_10_percent(cust_df):
    m = customer_metrics(cust_df)
    p = pareto_analysis(m)
    # ceil(10 * 0.10) = 1 top customer -> 1000 / 1580 = 63.29%
    assert p["top_10pct_count"] == 1
    assert p["total_customers"] == 10
    assert p["top_10pct_revenue_share_pct"] == pytest.approx(63.29, abs=0.01)
    assert len(p["cumulative"]) == 10
    assert p["cumulative"]["cum_revenue_pct"].iloc[-1] == pytest.approx(100.0)

    summary = customer_summary(m, p)
    assert summary["highest_spending_customer"] == "Cust1"
    assert summary["most_frequent_orders"] == 1
    assert summary["average_customer_spending"] == pytest.approx(158.0)


def test_pareto_empty():
    p = pareto_analysis(pd.DataFrame())
    assert p["top_10pct_count"] == 0
    assert p["top_10pct_revenue_share_pct"] == 0.0
    assert p["cumulative"].empty


def test_rfm_segments(cust_df):
    rfm = build_rfm(cust_df)
    assert len(rfm) == 10
    for col in ["recency_days", "frequency", "monetary", "r_score", "f_score", "m_score", "segment"]:
        assert col in rfm.columns
    seg = segment_summary(rfm)
    assert seg["customer_count"].sum() == 10
    assert seg["total_revenue"].sum() == pytest.approx(cust_df["total_revenue"].sum())
    assert seg["revenue_share_pct"].sum() == pytest.approx(100.0, abs=0.05)


def test_rfm_empty():
    assert build_rfm(pd.DataFrame(columns=REQUIRED_COLUMNS)).empty
    assert segment_summary(pd.DataFrame()).empty


def test_recommendations_from_metrics(cust_df):
    res = run_analysis(cust_df)
    recs = res["recommendations"]
    assert len(recs) >= 3
    for rec in recs:
        assert rec["evidence"] and rec["impact"] and rec["action"]
        assert "$" in rec["evidence"] or "%" in rec["evidence"]


def test_report_generation(tmp_path, cust_df):
    # Build a small but complete analysis result
    res = run_analysis(cust_df)
    brief = generate_business_brief(res, tmp_path / "brief.pdf")
    detail = generate_detailed_report(res, tmp_path / "detail.pdf")
    assert brief.exists() and brief.stat().st_size > 1000
    assert detail.exists() and detail.stat().st_size > 3000
