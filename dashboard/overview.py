"""Page 1: Executive Overview."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.common import CHART_COLORS, analyze_filtered, banner, compact_money, empty_state, money


def render(filtered_df, full_results, source):
    st.title("Executive Overview")
    banner(source, full_results["cleaning_report"])
    if filtered_df.empty:
        empty_state()
        return

    res = analyze_filtered(filtered_df)
    k = res["kpis"]
    growth = res["growth"]
    cat = res["category_summary"]
    pareto = res["pareto"]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Revenue", compact_money(k["total_revenue"]), help="Sum of Quantity × Unit Price for all filtered transactions.")
    c2.metric("Total Orders", f"{k['total_orders']:,}", help="Count of unique order IDs.")
    c3.metric("Total Customers", f"{k['total_customers']:,}", help="Count of unique customer IDs.")
    c4.metric("Average Order Value", money(k["average_order_value"]), help="Total Revenue / Total Orders.")
    c5.metric("Revenue Growth (Latest MoM)", f"{growth.get('latest_mom_growth_pct', 0):+.2f}%", help="Month-over-month revenue change in the most recent month with a prior month.")

    st.markdown("---")
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Monthly Revenue Trend")
        m = res["monthly"]
        fig = px.line(
            m, x="year_month", y="monthly_revenue", markers=True,
            labels={"year_month": "Year-Month", "monthly_revenue": "Revenue ($)"},
            title="Revenue over time",
            color_discrete_sequence=[CHART_COLORS[1]],
        )
        fig.update_layout(hovermode="x unified", height=340, margin=dict(t=40))
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Revenue by Category")
        cp = res["category_performance"]
        fig = px.bar(
            cp.sort_values("total_revenue"), x="total_revenue", y="category", orientation="h",
            labels={"total_revenue": "Revenue ($)", "category": "Category"},
            color="category", color_discrete_sequence=CHART_COLORS,
        )
        fig.update_layout(showlegend=False, height=340, margin=dict(t=20))
        st.plotly_chart(fig, width="stretch")

    st.subheader("Key Analytical Highlights")
    h1, h2, h3 = st.columns(3)
    h1.info(f"**Best month:** {growth.get('best_month', 'N/A')} — {money(growth.get('best_month_revenue', 0))}\n\n**Lowest month:** {growth.get('worst_month', 'N/A')} — {money(growth.get('worst_month_revenue', 0))}")
    h2.info(f"**Top category:** {cat.get('top_category', 'N/A')} — {cat.get('top_category_share_pct', 0):.1f}% of revenue\n\n**Lowest category:** {cat.get('bottom_category', 'N/A')} — {cat.get('bottom_category_share_pct', 0):.1f}%")
    h3.info(f"**Top 10% customers** ({pareto.get('top_10pct_count', 0)} of {pareto.get('total_customers', 0)}) contributed **{pareto.get('top_10pct_revenue_share_pct', 0):.1f}%** of revenue — {money(pareto.get('top_10pct_revenue', 0))}")

    st.caption("Mandatory analysis: sales trends, category performance, customer analytics and top-10% Pareto. RFM segmentation is an optional enhancement shown on its own page.")

