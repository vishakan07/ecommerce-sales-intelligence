"""Tests for dataset loading, validation, cleaning, and feature engineering."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from config import REQUIRED_COLUMNS
from src.data_cleaning import clean_dataset, save_processed
from src.data_loader import DataValidationError, dataset_profile, load_and_validate, normalize_columns, validate_columns
from src.feature_engineering import add_customer_features, add_date_features, engineer_features


@pytest.fixture
def sample_raw():
    df = pd.DataFrame({
        "order_id": ["ORD-1", "ORD-2", "ORD-3", "ORD-4", "ORD-4", "ORD-6", "ORD-7", "ORD-8"],
        "order_date": ["2024-01-05 10:00:00", "2024-01-12", "2024-02-01", "bad-date",
                       "2024-01-05 10:00:00", "2024-02-10", "2024-03-01", "2024-03-05"],
        "customer_id": ["C1", "C2", "C1", "C3", "C3", "C2", None, "C4"],
        "customer_name": ["Alice", "Bob", "Alice", "Carol", "Carol", None, "Dan", "Eve"],
        "category": ["Electronics", " electronics ", "Home ", "BOOK", "BOOK", "Sports", "Beauty", "Fashion"],
        "product_name": ["Phone", "Laptop", "Lamp", "Novel", "Novel", "Mat", "Cream", "Shirt"],
        "quantity": [2, 1, 3, -1, -1, 1, 1, 2],
        "unit_price": [100.0, 500.0, 50.0, 20.0, 20.0, 40.0, -5.0, 30.0],
        "amount": [200.0, 500.0, 150.0, -20.0, -20.0, 40.0, -5.0, 60.0],
        "payment_method": ["UPI", "Card", "UPI", None, None, "Card", "Cash", "UPI"],
        "region": ["North", "South", "North", "East", "East", None, "West", "North"],
    })
    # append an exact duplicate of the first row
    return pd.concat([df, df.iloc[[0]]], ignore_index=True)


def test_clean_dataset_basic(sample_raw):
    clean, report = clean_dataset(sample_raw)
    assert report["rows_before"] == 9
    assert report["invalid_dates"] == 1
    assert report["duplicates_removed"] == 1
    assert report["rows_after"] == 5
    assert report["missing_after"] == 0
    assert report["duplicates_after"] == 0
    # Recalculated revenue
    assert (clean["amount"] == clean["quantity"] * clean["unit_price"]).all()
    # Standardized categories
    assert set(clean["category"]) <= {"Electronics", "Home", "Books", "Sports", "Beauty", "Fashion"}


def test_clean_dataset_revenue_recalculation(sample_raw):
    clean, _ = clean_dataset(sample_raw)
    row = clean[clean["order_id"] == "ORD-1"].iloc[0]
    assert row["amount"] == pytest.approx(200.0)
    assert row["quantity"] == 2
    assert row["unit_price"] == pytest.approx(100.0)


def test_clean_dataset_empty():
    df = pd.DataFrame(columns=REQUIRED_COLUMNS)
    clean, report = clean_dataset(df)
    assert clean.empty
    assert report["rows_after"] == 0


def test_clean_dataset_invalid_column_handling():
    df = pd.DataFrame({"order_id": ["A"], "order_date": ["2024-01-01"]})
    clean, _ = clean_dataset(df)
    assert clean.empty  # missing customer_id drops


def test_date_feature_extraction(sample_raw):
    clean, _ = clean_dataset(sample_raw)
    feat = add_date_features(clean)
    for col in ["year", "month", "month_name", "quarter", "weekday", "day", "year_month"]:
        assert col in feat.columns
    first = feat.iloc[0]
    assert int(first["year"]) == 2024
    assert int(first["month"]) == 1
    assert first["month_name"] == "January"
    assert int(first["quarter"]) == 1
    assert first["year_month"] == "2024-01"


def test_revenue_and_customer_features(sample_raw):
    feat = engineer_features(clean_dataset(sample_raw)[0])
    assert (feat["total_revenue"] == feat["quantity"] * feat["unit_price"]).all()
    cust_rows = feat[feat["customer_id"] == "C1"]
    assert len(cust_rows) == 2
    assert all(cust_rows["customer_order_count"] == 2)
    expected = 2 * 100.0 + 3 * 50.0
    assert all(abs(cust_rows["customer_total_spending"] - expected) < 1e-6)


def test_load_and_validate_helpers(tmp_path):
    good = tmp_path / "good.csv"
    pd.DataFrame({c: [] for c in REQUIRED_COLUMNS}).to_csv(good, index=False)
    # empty rows file raises DataValidationError
    with pytest.raises(DataValidationError):
        load_and_validate(good)

    bad = tmp_path / "bad.csv"
    pd.DataFrame({"a": [1], "b": [2]}).to_csv(bad, index=False)
    with pytest.raises(DataValidationError, match="missing required columns"):
        load_and_validate(bad)

    with pytest.raises(FileNotFoundError):
        load_and_validate(tmp_path / "nonexistent.csv")

    # file-like upload (e.g. Streamlit UploadedFile)
    import io
    buf = io.BytesIO((",".join(REQUIRED_COLUMNS) + "\n").encode("utf-8"))
    buf.name = "empty_upload.csv"
    with pytest.raises(DataValidationError, match="no rows"):
        load_and_validate(buf)

    aliased = pd.DataFrame({
        "Order ID": ["1"], "Date": ["2024-01-01"], "Customer ID": ["C1"],
        "Customer": ["Alice"], "Product Category": ["Books"], "Product": ["Novel"],
        "Qty": [1], "Price": [10], "Total": [10], "Payment": ["UPI"], "Region": ["North"],
    })
    normalized = normalize_columns(aliased)
    assert validate_columns(normalized)["valid"]
    prof = dataset_profile(normalized)
    assert prof["rows"] == 1 and prof["columns"] == 11


def test_save_processed(tmp_path):
    clean, _ = clean_dataset(pd.DataFrame({c: [] for c in REQUIRED_COLUMNS}))
    out = save_processed(clean, tmp_path / "processed.csv")
    assert out.exists()
