"""Data cleaning and preprocessing pipeline."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import CATEGORIES, PROCESSED_DATA_PATH, REQUIRED_COLUMNS


CATEGORY_CANONICAL = {c.lower(): c for c in CATEGORIES}
# common misspellings / variants
CATEGORY_ALIASES = {
    "electonic": "Electronics",
    "electonics": "Electronics",
    "home & living": "Home",
    "home and living": "Home",
    "book": "Books",
    "sport": "Sports",
    "beauty & personal care": "Beauty",
}


def _coerce_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean and validate the raw dataset.

    Returns (clean_df, report) where report summarizes actions taken.
    """
    report: dict = {}
    before_rows = len(df)
    work = df.copy()

    # Standardize column names just in case
    work.columns = [c.strip().lower() for c in work.columns]

    # Ensure required columns exist (caller should validate, but be safe)
    for col in REQUIRED_COLUMNS:
        if col not in work.columns:
            work[col] = np.nan

    report["rows_before"] = before_rows
    report["missing_before"] = int(work.isna().sum().sum())
    report["duplicates_before"] = int(work.duplicated().sum())

    # Strip string columns
    str_cols = ["order_id", "customer_id", "customer_name", "category", "product_name", "payment_method", "region"]
    for col in str_cols:
        if col in work.columns:
            work[col] = work[col].astype("string").str.strip()

    # Clean category names
    def normalize_category(value: object) -> object:
        if pd.isna(value):
            return np.nan
        raw = str(value).strip()
        key = raw.lower()
        if key in CATEGORY_CANONICAL:
            return CATEGORY_CANONICAL[key]
        if key in CATEGORY_ALIASES:
            return CATEGORY_ALIASES[key]
        # title-case fallback; keep if it maps
        titled = raw.title()
        if titled.lower() in CATEGORY_CANONICAL:
            return CATEGORY_CANONICAL[titled.lower()]
        return raw.title()

    work["category"] = work["category"].apply(normalize_category)
    report["unknown_categories"] = sorted(
        [c for c in work["category"].dropna().unique().tolist() if c not in CATEGORIES]
    )

    # Parse dates (mixed formats such as 'YYYY-MM-DD HH:MM:SS' and 'YYYY-MM-DD')
    try:
        work["order_date"] = pd.to_datetime(work["order_date"], errors="coerce", format="mixed")
    except (TypeError, ValueError):
        work["order_date"] = pd.to_datetime(work["order_date"], errors="coerce")
    invalid_dates = int(work["order_date"].isna().sum())
    report["invalid_dates"] = invalid_dates
    work = work.dropna(subset=["order_date"])

    # Numeric coercion
    work["quantity"] = _coerce_numeric(work["quantity"])
    work["unit_price"] = _coerce_numeric(work["unit_price"])
    work["amount"] = _coerce_numeric(work["amount"])

    # Fix invalid numeric values
    invalid_qty = int((work["quantity"].isna() | (work["quantity"] <= 0)).sum())
    invalid_price = int((work["unit_price"].isna() | (work["unit_price"] <= 0)).sum())
    report["invalid_quantity_rows"] = invalid_qty
    report["invalid_price_rows"] = invalid_price

    # Drop rows missing critical identifiers
    critical = ["order_id", "customer_id"]
    before_critical = len(work)
    work = work.dropna(subset=critical)
    report["dropped_missing_critical"] = before_critical - len(work)

    # Resolve canonical customer name per customer_id before filling missing names
    known_names = (
        work[work["customer_name"].notna() & (work["customer_name"] != "Unknown Customer")]
        .groupby("customer_id")["customer_name"]
        .first()
    )
    work["customer_name"] = work["customer_name"].fillna(work["customer_id"].map(known_names))
    work["customer_name"] = work["customer_name"].fillna("Unknown Customer")
    work["payment_method"] = work["payment_method"].fillna("Unknown")
    work["region"] = work["region"].fillna("Unknown")
    work["category"] = work["category"].fillna("Uncategorized")
    work["product_name"] = work["product_name"].fillna("Unknown Product")

    # For missing/invalid quantity or price, drop (can't reliably compute revenue)
    before_num = len(work)
    work = work[work["quantity"].notna() & (work["quantity"] > 0)]
    work = work[work["unit_price"].notna() & (work["unit_price"] > 0)]
    report["dropped_invalid_numeric"] = before_num - len(work)

    # Recalculate amount = quantity * unit_price (source of truth)
    work["quantity"] = work["quantity"].astype(int)
    work["unit_price"] = work["unit_price"].astype(float).round(2)
    work["amount"] = (work["quantity"] * work["unit_price"]).round(2)

    # Remove duplicates
    before_dedup = len(work)
    work = work.drop_duplicates()
    report["duplicates_removed"] = before_dedup - len(work)

    # Also remove duplicate order_ids keeping first (order_id should be unique per row)
    before_order_dedup = len(work)
    work = work.drop_duplicates(subset=["order_id"], keep="first")
    report["duplicate_order_ids_removed"] = before_order_dedup - len(work)

    # Final types
    work["order_id"] = work["order_id"].astype(str)
    work["customer_id"] = work["customer_id"].astype(str)

    # Sort
    work = work.sort_values(["order_date", "order_id"]).reset_index(drop=True)

    report["rows_after"] = len(work)
    report["missing_after"] = int(work.isna().sum().sum())
    report["duplicates_after"] = int(work.duplicated().sum())
    report["rows_removed_total"] = before_rows - len(work)
    report["date_min"] = str(work["order_date"].min().date()) if not work.empty else None
    report["date_max"] = str(work["order_date"].max().date()) if not work.empty else None

    return work, report


def save_processed(df: pd.DataFrame, path: str | Path = PROCESSED_DATA_PATH) -> Path:
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return out
