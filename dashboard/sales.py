"""Page 2: Sales Analytics."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import CHART_COLORS, analyze_filtered, empty_state, money


def render(filtered_df, full_results, source):
    st.title("Sales Analytics")
    if filtered_df.empty:
        empty_state()
        return
    res = analyze_filtered(filtered_df)
    m = res["monthly"]
    growth = res["growth"]

    a, b, c, d = st.columns(4)
    a.metric("Total Revenue", money(res["kpis"]["total_revenue"]))
    b.metric("Best Month", growth.get("best_month", "N/A"), money(growth.get("best_month_revenue", 0)))
    c.metric("Lowest Month", growth.get("worst_month", "N/A"), money(growth.get("worst_month_revenue", 0)))
    d.metric("Average MoM Growth", f"{growth.get('average_mom_growth_pct', 0):+.2f}%")

    st.subheader("Monthly Revenue Line Chart")
    fig = px.line(m, x="year_month", y="monthly_revenue", markers=True,
                  title="Monthly Revenue", labels={"year_month": "Year-Month", "monthly_revenue": "Revenue ($)"},
                  color_discrete_sequence=[CHART_COLORS[1]])
    fig.update_traces(hovertemplate="%{x}<br>Revenue: $%{y:,.2f}<extra></extra>")
    fig.update_layout(hovermode="x unified", height=360)
    st.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)
    with left:
        st.subheader("Month-over-Month Revenue Growth (%)")
        g = m.dropna(subset=["mom_growth_pct"])
        colors = [CHART_COLORS[3] if v >= 0 else CHART_COLORS[7] for v in g["mom_growth_pct"]]
        fig = px.bar(g, x="year_month", y="mom_growth_pct", color=colors,
                     title="MoM Revenue Growth", labels={"year_month": "Year-Month", "mom_growth_pct": "Growth (%)"})
        fig.update_layout(showlegend=False, height=320)
        fig.add_hline(y=0, line_width=1, line_color="black")
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Monthly Order Count")
        fig = px.bar(m, x="year_month", y="monthly_orders",
                     title="Orders per Month", labels={"year_month": "Year-Month", "monthly_orders": "Orders"},
                     color_discrete_sequence=[CHART_COLORS[2]])
        fig.update_layout(height=320)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Best and Worst Month Comparison")
    if not m.empty:
        comparison = m.loc[[m["monthly_revenue"].idxmax(), m["monthly_revenue"].idxmin()]].copy()
        fig = px.bar(comparison, x="year_month", y="monthly_revenue", color="year_month",
                     title="Best vs. Lowest Revenue Month", labels={"year_month": "Year-Month", "monthly_revenue": "Revenue ($)"},
                     color_discrete_sequence=[CHART_COLORS[3], CHART_COLORS[7]])
        fig.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig, width="stretch")

    yearly = res["yearly"]
    if len(yearly) > 1:
        st.subheader("Yearly Revenue Comparison")
        fig = px.bar(yearly, x="year", y="yearly_revenue", text=yearly["yearly_revenue"].apply(lambda v: f"${v:,.0f}"),
                     title="Total Revenue by Year", labels={"year": "Year", "yearly_revenue": "Revenue ($)"},
                     color_discrete_sequence=[CHART_COLORS[0]])
        fig.update_layout(height=300)
        st.plotly_chart(fig, width="stretch")

    with st.expander("Monthly aggregation table (GroupBy + pct_change)"):
        st.dataframe(m, width="stretch", hide_index=True)

