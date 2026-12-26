"""Streamlit dashboard entry point.

Run with: streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import PROJECT_NAME, SYNTHETIC_DATA_NOTE
from dashboard.common import (
    PAGES,
    apply_sidebar_filters,
    apply_theme,
    get_active_raw_df,
    get_results,
    handle_upload,
)
from dashboard import overview, sales, categories, customers, segmentation, recommendations, data_explorer


def main() -> None:
    apply_theme()

    st.sidebar.title("📊 " + PROJECT_NAME)
    st.sidebar.caption("E-Commerce Sales & Customer Analytics")
    page = st.sidebar.radio("Navigation", PAGES, label_visibility="collapsed")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Dataset")
    uploaded = st.sidebar.file_uploader("Upload custom CSV", type=["csv"], key="sidebar_uploader",
                                        help="Optional: replace synthetic data with your own CSV containing the required columns.")
    if uploaded is not None:
        handle_upload(uploaded)
    if st.session_state.get("custom_df") is not None:
        if st.sidebar.button("Reset to synthetic dataset"):
            st.session_state["custom_df"] = None
            st.session_state.pop("analysis_results", None)
            st.session_state.pop("analysis_key", None)
            st.rerun()

    raw_df, source = get_active_raw_df()
    full_results = get_results()

    st.sidebar.markdown("---")
    st.sidebar.info(SYNTHETIC_DATA_NOTE if "Synthetic" in source else "Analyzing user-uploaded CSV dataset.")

    if page == "Data Explorer":
        data_explorer.render(raw_df, full_results, source)
        return

    filtered_df, _filters = apply_sidebar_filters(full_results["df"])
    renderers = {
        "Executive Overview": overview.render,
        "Sales Analytics": sales.render,
        "Category Analytics": categories.render,
        "Customer Analytics": customers.render,
        "Customer Segmentation (Optional)": segmentation.render,
        "Business Recommendations": recommendations.render,
    }
    renderers[page](filtered_df, full_results, source)


if __name__ == "__main__":
    main()
