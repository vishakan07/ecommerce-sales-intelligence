"""Shared Streamlit UI helpers and active dataset state."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import RAW_DATA_PATH, SYNTHETIC_DATA_NOTE
from src.data_loader import DataValidationError, load_and_validate
from src.analysis_pipeline import run_analysis

CHART_COLORS = [
    "#1B365D", "#2B6CB0", "#38A169", "#D69E2E", "#805AD5", "#DD6B20", "#319795", "#E53E3E"
]

CUSTOM_CSS = """
<style>
.main .block-container {padding-top: 1.4rem; max-width: 1320px;}
[data-testid="stMetric"] {
    background: #f4f7fb; border: 1px solid #dbe4ef; border-radius: 10px;
    padding: 14px 16px; box-shadow: 0 1px 3px rgba(27,54,93,0.06);
}
[data-testid="stMetricLabel"] {color: #4a5568; font-size: 0.82rem; font-weight: 600;}
[data-testid="stMetricValue"] {color: #1B365D; font-size: 1.55rem; font-weight: 700;}
[data-testid="stMetricDelta"] {font-size: 0.82rem;}
h1 {color: #1B365D; font-weight: 700;}
h2 {color: #1B365D; font-weight: 600;}
h3 {color: #2B6CB0; font-weight: 600;}
div[data-testid="stSidebarNav"] {background: #f8fafc;}
.stAlert {border-radius: 8px;}
</style>
"""

PAGES = [
    "Executive Overview",
    "Sales Analytics",
    "Category Analytics",
    "Customer Analytics",
    "Customer Segmentation (Optional)",
    "Business Recommendations",
    "Data Explorer",
]


def apply_theme() -> None:
    st.set_page_config(page_title="E-COMMERCE SALES INTELLIGENCE", layout="wide", initial_sidebar_state="expanded")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _load_default_dataset() -> pd.DataFrame:
    return load_and_validate(ROOT / RAW_DATA_PATH)


def get_active_raw_df() -> tuple[pd.DataFrame, str]:
    """Return the active raw DataFrame and its source label."""
    if "custom_df" in st.session_state and st.session_state["custom_df"] is not None:
        return st.session_state["custom_df"], "User-uploaded CSV"
    return _load_default_dataset(), "Synthetic dataset (generated)"


def get_results() -> dict:
    """Run the shared analysis pipeline on the active dataset (cached per source)."""
    raw_df, source = get_active_raw_df()
    key = f"results::{source}::{len(raw_df)}::{hash(tuple(raw_df.columns))}::{id(raw_df)}"
    if "analysis_results" not in st.session_state or st.session_state.get("analysis_key") != key:
        st.session_state["analysis_results"] = run_analysis(raw_df)
        st.session_state["analysis_key"] = key
    return st.session_state["analysis_results"]


def handle_upload(uploaded_file, key: str = "csv_uploader") -> None:
    """Validate an uploaded CSV and set session state."""
    if uploaded_file is None:
        return
    try:
        df = load_and_validate(uploaded_file)
        st.session_state["custom_df"] = df
        st.session_state["analysis_results"] = run_analysis(df)
        st.session_state.pop("analysis_key", None)
        st.success(f"Loaded '{uploaded_file.name}': {len(df):,} rows, {len(df.columns)} columns.")
    except (DataValidationError, FileNotFoundError, ValueError) as exc:
        st.error(f"Upload failed: {exc}")


def apply_sidebar_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Interactive global filters for analytical pages."""
    st.sidebar.markdown("---")
    st.sidebar.subheader("Global Filters")
    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()

    date_range = st.sidebar.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="global_date_range",
    )
    cats = sorted(df["category"].dropna().unique().tolist())
    selected_cats = st.sidebar.multiselect("Categories", cats, default=cats, key="global_categories")
    regions = sorted(df["region"].dropna().unique().tolist())
    selected_regions = st.sidebar.multiselect("Regions", regions, default=regions, key="global_regions")

    filtered = df.copy()
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_ts = pd.Timestamp(date_range[0])
        end_ts = pd.Timestamp(date_range[1]) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
        filtered = filtered[(filtered["order_date"] >= start_ts) & (filtered["order_date"] <= end_ts)]
    if selected_cats:
        filtered = filtered[filtered["category"].isin(selected_cats)]
    else:
        filtered = filtered.iloc[0:0]
    if selected_regions:
        filtered = filtered[filtered["region"].isin(selected_regions)]
    else:
        filtered = filtered.iloc[0:0]

    return filtered.reset_index(drop=True), {
        "date_range": date_range,
        "categories": selected_cats,
        "regions": selected_regions,
    }


@st.cache_data(show_spinner="Computing analytics...")
def analyze_filtered(_df: pd.DataFrame) -> dict:
    """Run the exact same analysis pipeline on the currently filtered dataset."""
    return run_analysis(_df)


def money(v: float) -> str:
    return f"${v:,.2f}"


def compact_money(v: float) -> str:
    if abs(v) >= 1_000_000:
        return f"${v/1_000_000:,.2f}M"
    if abs(v) >= 1_000:
        return f"${v/1_000:,.1f}K"
    return f"${v:,.2f}"


def banner(source: str, cr: dict) -> None:
    with st.expander("Dataset source & cleaning summary", expanded=False):
        st.info(SYNTHETIC_DATA_NOTE if "Synthetic" in source else "User-uploaded dataset. Verify source and assumptions before business use.")
        st.write(
            f"**Source:** {source} | **Period:** {cr['date_min']} to {cr['date_max']} | "
            f"**Raw rows:** {cr['rows_before']:,} → **Clean rows:** {cr['rows_after']:,} | "
            f"**Duplicates removed:** {cr['duplicates_removed']} | **Invalid dates removed:** {cr['invalid_dates']}"
        )


def empty_state() -> None:
    st.warning("No transactions match the current filters. Adjust the sidebar filters to view results.")
