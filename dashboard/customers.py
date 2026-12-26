"""Page 4: Customer Analytics & Mandatory Pareto Analysis."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import CHART_COLORS, analyze_filtered, compact_money, empty_state, money


def render(filtered_df, full_results, source):
    st.title("Customer Analytics")
    if filtered_df.empty:
        empty_state()
        return
    res = analyze_filtered(filtered_df)
    cm = res["customer_metrics"]
    top10 = res["top10_customers"]
    pareto = res["pareto"]
    cs = res["customer_summary"]

    a, b, c, d = st.columns(4)
    a.metric("Total Customers", f"{pareto['total_customers']:,}")
    b.metric("Avg Customer Spending", money(cs.get("average_customer_spending", 0)))
    c.metric("Highest Spending Customer", cs.get("highest_spending_customer", "N/A"), money(cs.get("highest_spending_amount", 0)))
    d.metric("Most Frequent Customer", cs.get("most_frequent_customer", "N/A"), f"{cs.get('most_frequent_orders', 0)} orders")

    st.success(
        f"**Mandatory Pareto result:** Top 10% of customers ({pareto['top_10pct_count']} of {pareto['total_customers']}) "
        f"generated **{pareto['top_10pct_revenue_share_pct']:.2f}%** of total revenue "
        f"({money(pareto['top_10pct_revenue'])} of {money(pareto['total_revenue'])}). "
        "Calculated from actual cumulative revenue contribution — the 80/20 rule is not assumed."
    )

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Top 10 Customers Bar Chart")
        fig = px.bar(top10.sort_values("total_spending"), x="total_spending", y="customer_name", orientation="h",
                     color="total_spending", color_continuous_scale="Blues",
                     labels={"total_spending": "Total Spending ($)", "customer_name": "Customer"},
                     title="Top 10 Customers by Total Spending")
        fig.update_layout(showlegend=False, height=360)
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Customer Revenue Distribution")
        fig = px.histogram(cm, x="total_spending", nbins=35, title="Distribution of Customer Total Spending",
                           labels={"total_spending": "Total Spending ($)", "count": "Customers"},
                           color_discrete_sequence=[CHART_COLORS[1]])
        avg = cs.get("average_customer_spending", 0)
        fig.add_vline(x=avg, line_dash="dash", line_color="#D69E2E", annotation_text=f"Mean {compact_money(avg)}")
        fig.update_layout(height=360)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Pareto Chart — Cumulative Revenue Contribution")
    cum = pareto["cumulative"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=cum["cum_customer_pct"], y=cum["cum_revenue_pct"], mode="lines",
                             name="Cumulative revenue %", line=dict(color=CHART_COLORS[1], width=3),
                             hovertemplate="Top %{x:.1f}% customers → %{y:.1f}% revenue<extra></extra>"))
    fig.add_hline(y=80, line_dash="dash", line_color="#E53E3E", annotation_text="80% reference")
    fig.add_vline(x=10, line_dash="dot", line_color="#38A169", annotation_text="Top 10% customers")
    fig.update_layout(
        xaxis_title="Cumulative % of Customers (ranked by spending)",
        yaxis_title="Cumulative % of Revenue",
        xaxis=dict(range=[0, 100]), yaxis=dict(range=[0, 102]), height=360,
    )
    st.plotly_chart(fig, width="stretch")

    st.subheader("Customer Spending Analysis — Top 10 Details")
    st.dataframe(top10, width="stretch", hide_index=True)
    with st.expander("All customer metrics"):
        st.dataframe(cm, width="stretch", hide_index=True)

