"""Page 5 (Optional Enhancement): RFM Customer Segmentation."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.common import CHART_COLORS, analyze_filtered, empty_state, money


def render(filtered_df, full_results, source):
    st.title("Customer Segmentation (Optional RFM Enhancement)")
    st.info(
        "**Optional additional feature:** Recency–Frequency–Monetary (RFM) segmentation using quintile scoring. "
        "This complements — and does not replace — the mandatory top-10% Pareto analysis on the Customer Analytics page."
    )
    if filtered_df.empty:
        empty_state()
        return
    res = analyze_filtered(filtered_df)
    seg = res["segment_summary"]
    rfm = res["rfm"]

    a, b, c = st.columns(3)
    a.metric("Customers Segmented", f"{len(rfm):,}")
    b.metric("Segments", f"{seg['segment'].nunique()}")
    if not seg.empty:
        top_seg = seg.iloc[0]
        c.metric("Largest Revenue Segment", top_seg["segment"], f"{top_seg['revenue_share_pct']:.1f}% of revenue")

    left, right = st.columns(2)
    with left:
        st.subheader("Customer Distribution by Segment")
        fig = px.bar(seg.sort_values("customer_count"), x="customer_count", y="segment", orientation="h",
                     color="segment", color_discrete_sequence=CHART_COLORS, title="Number of Customers per RFM Segment",
                     labels={"customer_count": "Customers", "segment": "Segment"})
        fig.update_layout(showlegend=False, height=340)
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Segment Revenue Contribution")
        fig = px.pie(seg, values="total_revenue", names="segment", title="Revenue Share by Segment",
                     color="segment", color_discrete_sequence=CHART_COLORS)
        fig.update_layout(height=340)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Segment Summary Table")
    st.dataframe(seg, width="stretch", hide_index=True)

    with st.expander("RFM methodology and customer-level scores"):
        st.write(
            "**Recency:** days since last purchase (lower is better, reversed quintile score). "
            "**Frequency:** distinct order count. **Monetary:** total spending. "
            "Scores 1–5 per dimension via quintiles; segments combine R/F/M thresholds: "
            "High-Value (M≥4, F≥4, R≥3), Loyal (F≥4, M≥3), Potential Loyalists (R≥4, F≥3), "
            "New (R≥4), At-Risk (R≤2 and low F or M), otherwise Regular."
        )
        st.dataframe(rfm, width="stretch", hide_index=True)

