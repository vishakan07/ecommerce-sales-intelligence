"""Data loading utilities for the E-Commerce Sales Intelligence project."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import REQUIRED_COLUMNS


class DataValidationError(ValueError):
    """Raised when an input dataset does not meet expected schema requirements."""


def load_csv(source: str | Path | object) -> pd.DataFrame:
    """Load a CSV file or file-like object (e.g. Streamlit UploadedFile) with friendly errors."""
    label = getattr(source, "name", str(source))
    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found: {path}")
        target: object = path
    else:
        target = source  # binary/text file-like buffer
    try:
        df = pd.read_csv(target)
    except pd.errors.EmptyDataError as exc:
        raise DataValidationError("The selected CSV file is empty.") from exc
    except Exception as exc:
        raise DataValidationError(f"Unable to read CSV file '{label}': {exc}") from exc
    if df.empty:
        raise DataValidationError("The dataset contains no rows.")
    return df


def validate_columns(df: pd.DataFrame, required: Iterable[str] = REQUIRED_COLUMNS) -> dict:
    """Validate required columns and return a report.

    Returns a dict with keys: missing, extra, valid.
    """
    required_set = {c.strip().lower() for c in required}
    actual_map = {c.strip().lower(): c for c in df.columns}
    actual_set = set(actual_map.keys())

    missing = sorted(required_set - actual_set)
    extra = sorted(actual_set - required_set)
    return {
        "missing": missing,
        "extra": extra,
        "valid": len(missing) == 0,
    }


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names to the canonical schema names where possible."""
    rename_map = {}
    for col in df.columns:
        key = col.strip().lower().replace(" ", "_")
        # common aliases
        aliases = {
            "orderid": "order_id",
            "order_date_time": "order_date",
            "date": "order_date",
            "customerid": "customer_id",
            "cust_id": "customer_id",
            "customer": "customer_name",
            "name": "customer_name",
            "product_category": "category",
            "product": "product_name",
            "qty": "quantity",
            "price": "unit_price",
            "unitprice": "unit_price",
            "total_amount": "amount",
            "total": "amount",
            "sales": "amount",
            "revenue": "amount",
            "payment": "payment_method",
            "paymentmode": "payment_method",
            "location": "region",
            "state": "region",
        }
        canonical = aliases.get(key, key)
        rename_map[col] = canonical
    out = df.rename(columns=rename_map)
    # keep only known columns in canonical order when present
    ordered = [c for c in REQUIRED_COLUMNS if c in out.columns]
    extras = [c for c in out.columns if c not in ordered]
    return out[ordered + extras]


def load_and_validate(source: str | Path | object) -> pd.DataFrame:
    """Load a CSV, normalize columns, and validate required schema."""
    df = load_csv(source)
    df = normalize_columns(df)
    report = validate_columns(df)
    if not report["valid"]:
        missing = ", ".join(report["missing"])
        raise DataValidationError(
            "Dataset is missing required columns: "
            f"{missing}. Expected columns: {', '.join(REQUIRED_COLUMNS)}"
        )
    return df


def dataset_profile(df: pd.DataFrame) -> dict:
    """Return a basic profile used in UI and reports."""
    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": list(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_kb": round(float(df.memory_usage(deep=True).sum()) / 1024, 2),
    }
