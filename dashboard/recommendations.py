"""Page 6: Business Recommendations (automatically derived)."""

from __future__ import annotations

import streamlit as st

from dashboard.common import analyze_filtered, empty_state, money


def render(filtered_df, full_results, source):
    st.title("Business Recommendations")
    st.caption("Every recommendation below is generated from the currently filtered analytical results — no hardcoded statistics.")
    if filtered_df.empty:
        empty_state()
        return
    res = analyze_filtered(filtered_df)
    recs = res["recommendations"]
    priority_color = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}

    for i, rec in enumerate(recs, start=1):
        with st.container(border=True):
            st.subheader(f"{i}. {rec['title']}")
            st.markdown(f"**Category:** {rec['category']} &nbsp;|&nbsp; **Priority:** {priority_color.get(rec['priority'], '•')} {rec['priority']}")
            st.markdown(f"**Calculated evidence:** {rec['evidence']}")
            st.markdown(f"**Business impact:** {rec['impact']}")
            st.markdown(f"**Practical action:** {rec['action']}")

    st.markdown("---")
    st.subheader("Supporting Metrics")
    k, p, g, c = st.columns(4)
    k.metric("Total Revenue", money(res["kpis"]["total_revenue"]))
    p.metric("Top 10% Share", f"{res['pareto']['top_10pct_revenue_share_pct']:.2f}%")
    g.metric("Best Month", res["growth"].get("best_month", "N/A"))
    c.metric("Top Category", res["category_summary"].get("top_category", "N/A"))
