"""Tests for sales trend and category analyses."""

from __future__ import annotations

import pandas as pd
import pytest

from src.category_analysis import category_performance, category_summary, monthly_category_pivot
from src.feature_engineering import engineer_features
from src.sales_analysis import compute_kpis, monthly_growth_summary, monthly_sales, yearly_sales


@pytest.fixture
def feat_df():
    df = pd.DataFrame({
        "order_id": ["O1", "O2", "O3", "O4", "O5", "O6"],
        "order_date": ["2023-12-01", "2023-12-15", "2024-01-02", "2024-01-20", "2024-02-05", "2024-02-11"],
        "customer_id": ["C1", "C2", "C1", "C3", "C2", "C1"],
        "customer_name": ["A", "B", "A", "C", "B", "A"],
        "category": ["Electronics", "Books", "Electronics", "Home", "Books", "Home"],
        "product_name": ["P"] * 6,
        "quantity": [1, 2, 1, 1, 3, 2],
        "unit_price": [100.0, 50.0, 200.0, 100.0, 50.0, 25.0],
        "amount": [0.0] * 6,
        "payment_method": ["UPI"] * 6,
        "region": ["North"] * 6,
    })
    return engineer_features(df)


def test_compute_kpis(feat_df):
    k = compute_kpis(feat_df)
    expected = 100 + 100 + 200 + 100 + 150 + 50
    assert k["total_revenue"] == pytest.approx(expected)
    assert k["total_orders"] == 6
    assert k["total_customers"] == 3
    assert k["average_order_value"] == pytest.approx(expected / 6)


def test_monthly_aggregation_and_growth(feat_df):
    m = monthly_sales(feat_df)
    assert list(m["year_month"]) == ["2023-12", "2024-01", "2024-02"]
    assert m["monthly_revenue"].tolist() == pytest.approx([200.0, 300.0, 200.0])
    assert m["monthly_orders"].tolist() == [2, 2, 2]
    assert m["monthly_aov"].tolist() == pytest.approx([100.0, 150.0, 100.0])
    # pct_change on monthly revenue
    assert m.iloc[0]["mom_growth_pct"] != m.iloc[0]["mom_growth_pct"]  # NaN
    assert m.iloc[1]["mom_growth_pct"] == pytest.approx(50.0)
    assert m.iloc[2]["mom_growth_pct"] == pytest.approx(-33.33, abs=0.01)

    g = monthly_growth_summary(m)
    assert g["best_month"] == "2024-01"
    assert g["worst_month"] == "2023-12"
    assert g["average_mom_growth_pct"] == pytest.approx(8.335, abs=0.01)


def test_yearly_sales(feat_df):
    y = yearly_sales(feat_df)
    assert y["year"].tolist() == [2023, 2024]
    assert y["yearly_revenue"].tolist() == pytest.approx([200.0, 500.0])


def test_category_performance_and_pivot(feat_df):
    perf = category_performance(feat_df)
    assert perf["total_revenue"].sum() == pytest.approx(700.0)
    assert perf.iloc[0]["category"] == "Electronics"
    assert perf.iloc[0]["total_revenue"] == pytest.approx(300.0)
    assert perf["category_rank"].tolist() == [1, 2, 3]
    assert perf["revenue_contribution_pct"].sum() == pytest.approx(100.0, abs=0.05)

    pivot = monthly_category_pivot(feat_df)
    assert pivot.loc["2023-12", "Books"] == pytest.approx(100.0)
    assert pivot.loc["2024-01", "Home"] == pytest.approx(100.0)
    assert pivot.loc["2024-02", "Books"] == pytest.approx(150.0)

    cs = category_summary(perf)
    assert cs["top_category"] == "Electronics"
    assert cs["bottom_category"] == "Home"


def test_empty_dataframes():
    empty = engineer_features(pd.DataFrame(columns=[
        "order_id", "order_date", "customer_id", "customer_name", "category",
        "product_name", "quantity", "unit_price", "amount", "payment_method", "region"
    ]))
    assert compute_kpis(empty)["total_revenue"] == 0.0
    assert monthly_sales(empty).empty
    assert monthly_growth_summary(monthly_sales(empty)) == {}
    assert category_performance(empty).empty
