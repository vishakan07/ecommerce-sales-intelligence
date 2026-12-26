"""Page 3: Category Analytics."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.common import CHART_COLORS, analyze_filtered, empty_state, money


def render(filtered_df, full_results, source):
    st.title("Category Analytics")
    if filtered_df.empty:
        empty_state()
        return
    res = analyze_filtered(filtered_df)
    perf = res["category_performance"]
    pivot = res["category_pivot"]
    cs = res["category_summary"]

    a, b, c = st.columns(3)
    a.metric("Highest Revenue Category", cs.get("top_category", "N/A"), money(cs.get("top_category_revenue", 0)))
    b.metric("Highest Share", f"{cs.get('top_category_share_pct', 0):.1f}%")
    c.metric("Lowest Revenue Category", cs.get("bottom_category", "N/A"), money(cs.get("bottom_category_revenue", 0)))

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Category Revenue Bar Chart")
        fig = px.bar(perf.sort_values("total_revenue"), x="total_revenue", y="category", orientation="h",
                     color="category", color_discrete_sequence=CHART_COLORS,
                     labels={"total_revenue": "Revenue ($)", "category": "Category"}, title="Total Revenue by Category")
        fig.update_layout(showlegend=False, height=340)
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Category Contribution Pie Chart")
        fig = px.pie(perf, values="total_revenue", names="category", title="Revenue Contribution (%)",
                     color="category", color_discrete_sequence=CHART_COLORS)
        fig.update_layout(height=340)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Monthly × Category Revenue Heatmap")
    fig = px.imshow(pivot, aspect="auto", color_continuous_scale="Blues",
                    labels=dict(x="Category", y="Year-Month", color="Revenue ($)"),
                    title="Monthly Category Revenue Pivot Heatmap")
    fig.update_layout(height=max(280, 32 * len(pivot) + 90))
    st.plotly_chart(fig, width="stretch")

    st.subheader("Category Performance Comparison")
    fig = px.bar(perf, x="category", y=["total_revenue", "average_revenue"], barmode="group",
                 title="Total vs. Average Revenue per Category",
                 labels={"value": "Revenue ($)", "category": "Category", "variable": "Measure"},
                 color_discrete_sequence=[CHART_COLORS[0], CHART_COLORS[2]])
    fig.update_layout(height=330)
    st.plotly_chart(fig, width="stretch")

    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("Category Metrics (GroupBy)")
        st.dataframe(perf, width="stretch", hide_index=True)
    with col2:
        st.subheader("Month × Category Pivot Table")
        st.dataframe(pivot.style.format("${:,.0f}"), width="stretch")

