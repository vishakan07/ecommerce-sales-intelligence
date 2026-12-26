"""Page 7: Data Explorer — CSV upload, filters, preview, and download."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import REQUIRED_COLUMNS, SYNTHETIC_DATA_NOTE
from dashboard.common import get_active_raw_df, handle_upload


def render(filtered_df, full_results, source):
    st.title("Data Explorer")
    st.markdown("Upload your own CSV, inspect records, filter rows, and download the filtered dataset.")

    uploaded = st.file_uploader(
        "Upload a CSV dataset (required columns: " + ", ".join(REQUIRED_COLUMNS) + ")",
        type=["csv"],
        key="explorer_uploader",
    )
    if uploaded is not None:
        handle_upload(uploaded)
        st.rerun()

    raw_df, active_source = get_active_raw_df()
    st.caption(SYNTHETIC_DATA_NOTE if "Synthetic" in active_source else "User-uploaded CSV dataset.")
    st.markdown(f"**Active dataset:** {active_source} — {len(raw_df):,} rows × {len(raw_df.columns)} columns")

    st.subheader("Data Quality & Schema")
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Rows", f"{len(raw_df):,}")
    q2.metric("Columns", f"{len(raw_df.columns)}")
    q3.metric("Missing Values", f"{int(raw_df.isna().sum().sum()):,}")
    q4.metric("Duplicate Rows", f"{int(raw_df.duplicated().sum()):,}")
    with st.expander("Column names & data types"):
        st.dataframe(pd.DataFrame({"Column": raw_df.columns, "Dtype": raw_df.dtypes.astype(str)}), hide_index=True, width="stretch")

    # Explorer-specific filters on raw data
    st.subheader("Explorer Filters")
    work = raw_df.copy()
    work["_parsed_date"] = pd.to_datetime(work["order_date"], errors="coerce")

    c1, c2, c3 = st.columns(3)
    cats = sorted(work["category"].dropna().astype(str).unique().tolist())
    regions = sorted(work["region"].dropna().astype(str).unique().tolist())
    chosen_cats = c1.multiselect("Product categories", cats, default=cats, key="explorer_cats")
    chosen_regions = c2.multiselect("Regions", regions, default=regions, key="explorer_regions")
    search = c3.text_input("Search customer / product / order ID", key="explorer_search")

    valid_dates = work["_parsed_date"].dropna()
    if not valid_dates.empty:
        dr = st.date_input("Order date filter", value=(valid_dates.min().date(), valid_dates.max().date()),
                           min_value=valid_dates.min().date(), max_value=valid_dates.max().date(), key="explorer_dates")
        if isinstance(dr, (tuple, list)) and len(dr) == 2:
            start = pd.Timestamp(dr[0])
            end = pd.Timestamp(dr[1]) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
            work = work[(work["_parsed_date"] >= start) & (work["_parsed_date"] <= end) | work["_parsed_date"].isna()]
    if chosen_cats:
        work = work[work["category"].astype(str).isin(chosen_cats)]
    else:
        work = work.iloc[0:0]
    if chosen_regions:
        work = work[work["region"].astype(str).isin(chosen_regions)]
    else:
        work = work.iloc[0:0]
    if search.strip():
        q = search.strip().lower()
        mask = (
            work["customer_name"].fillna("").astype(str).str.lower().str.contains(q, regex=False)
            | work["customer_id"].fillna("").astype(str).str.lower().str.contains(q, regex=False)
            | work["product_name"].fillna("").astype(str).str.lower().str.contains(q, regex=False)
            | work["order_id"].fillna("").astype(str).str.lower().str.contains(q, regex=False)
        )
        work = work[mask]
    work = work.drop(columns=["_parsed_date"]).reset_index(drop=True)

    st.markdown(f"**Filtered preview:** {len(work):,} records")
    st.dataframe(work.head(200), width="stretch", hide_index=True)

    st.download_button(
        label="Download filtered data as CSV",
        data=work.to_csv(index=False).encode("utf-8"),
        file_name="filtered_ecommerce_sales.csv",
        mime="text/csv",
        disabled=work.empty,
    )

    with st.expander("Before-and-after cleaning summary (active dataset)"):
        cr = full_results["cleaning_report"]
        st.json(cr)

