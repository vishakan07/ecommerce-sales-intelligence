"""Automated, evidence-based business recommendation engine."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class Recommendation:
    title: str
    category: str
    evidence: str
    impact: str
    action: str
    priority: str


def generate_recommendations(
    kpis: dict,
    monthly: "pd.DataFrame",
    growth: dict,
    category_perf: "pd.DataFrame",
    category_summary: dict,
    customer_summary: dict,
    pareto: dict,
    segment_sum: "pd.DataFrame | None" = None,
) -> list[dict]:
    """Generate recommendations strictly from computed metrics."""
    recs: list[Recommendation] = []
    fmt = lambda v: f"${v:,.2f}"

    # 1. Customer loyalty / Pareto
    share = pareto.get("top_10pct_revenue_share_pct", 0.0)
    top_n = pareto.get("top_10pct_count", 0)
    total_cust = pareto.get("total_customers", 0)
    top_rev = pareto.get("top_10pct_revenue", 0.0)
    if share >= 30:
        recs.append(
            Recommendation(
                title="Protect and expand the top 10% customer cohort",
                category="Customer Loyalty",
                evidence=(
                    f"The top {top_n} of {total_cust} customers ({top_n / total_cust * 100:.1f}% of the customer base) "
                    f"generated {fmt(top_rev)} - {share:.1f}% of total revenue of {fmt(pareto.get('total_revenue', 0.0))}."
                ),
                impact=(
                    "Revenue is concentrated in a small high-value group; losing even a few of these "
                    "customers would materially reduce total revenue."
                ),
                action=(
                    "Launch a tiered loyalty / VIP program with dedicated account support, early access "
                    "to promotions, and personalized re-engagement triggers for this cohort."
                ),
                priority="High" if share >= 50 else "Medium",
            )
        )
    else:
        recs.append(
            Recommendation(
                title="Broaden the mid-tier customer base to reduce concentration risk",
                category="Customer Growth",
                evidence=(
                    f"The top {top_n} of {total_cust} customers contribute {share:.1f}% of total revenue "
                    f"({fmt(top_rev)}), below a strong 80/20 concentration pattern."
                ),
                impact=(
                    "Revenue is relatively diversified; growth should focus on increasing order "
                    "frequency and average order value across the wider customer base."
                ),
                action=(
                    "Run segmented email campaigns and cross-category bundles targeting repeat "
                    "purchasers, and track the top 10% share monthly."
                ),
                priority="Medium",
            )
        )

    # 2. Category improvement
    if not category_perf.empty:
        top = category_summary.get("top_category")
        top_rev = category_summary.get("top_category_revenue", 0.0)
        top_pct = category_summary.get("top_category_share_pct", 0.0)
        bottom = category_summary.get("bottom_category")
        bottom_rev = category_summary.get("bottom_category_revenue", 0.0)
        bottom_pct = category_summary.get("bottom_category_share_pct", 0.0)
        median_rev = float(category_perf["total_revenue"].median())
        recs.append(
            Recommendation(
                title=f"Investigate growth opportunities in {bottom}",
                category="Category Improvement",
                evidence=(
                    f"{top} leads with {fmt(top_rev)} ({top_pct:.1f}% of revenue), while {bottom} is "
                    f"the lowest revenue category at {fmt(bottom_rev)} ({bottom_pct:.1f}%). "
                    f"The median category revenue is {fmt(median_rev)}."
                ),
                impact=(
                    f"Closing part of the {fmt(max(0.0, median_rev - bottom_rev))} gap to the median "
                    "category would diversify revenue and lift overall sales."
                ),
                action=(
                    f"Audit {bottom} pricing, product assortment, and placement; test targeted "
                    "promotions and bundles with customers who buy adjacent categories."
                ),
                priority="Medium",
            )
        )

    # 3. Seasonal / monthly planning
    if growth:
        best_m = growth.get("best_month")
        best_r = growth.get("best_month_revenue", 0.0)
        worst_m = growth.get("worst_month")
        worst_r = growth.get("worst_month_revenue", 0.0)
        avg_g = growth.get("average_mom_growth_pct", 0.0)
        recs.append(
            Recommendation(
                title="Plan inventory and campaigns around seasonal peaks",
                category="Seasonal Sales",
                evidence=(
                    f"{best_m} was the strongest month at {fmt(best_r)} versus {worst_m} at {fmt(worst_r)} "
                    f"({fmt(best_r - worst_r)} difference). Average month-over-month growth was {avg_g:.2f}%."
                ),
                impact=(
                    "Aligning stock and marketing spend with high-demand months reduces stockouts "
                    "and avoids excess inventory in slower months."
                ),
                action=(
                    f"Pre-stock top-selling categories 4-6 weeks before {best_m} and schedule promotional "
                    f"campaigns in {worst_m} to smooth demand."
                ),
                priority="High",
            )
        )

    # 4. AOV / basket opportunity
    if kpis.get("average_order_value"):
        aov = kpis["average_order_value"]
        total_orders = kpis.get("total_orders", 0)
        target_aov = round(aov * 1.10, 2)
        uplift = round((target_aov - aov) * total_orders, 2)
        recs.append(
            Recommendation(
                title="Increase average order value with cross-category bundles",
                category="Basket Growth",
                evidence=(
                    f"Current average order value is {fmt(aov)} across {total_orders:,} orders; "
                    "a 10% AOV increase represents measurable upside."
                ),
                impact=f"A 10% AOV lift (to {fmt(target_aov)}) would add an estimated {fmt(uplift)} at current order volume.",
                action="Introduce 'frequently bought together' bundles and a free-shipping threshold above the current AOV.",
                priority="Low",
            )
        )

    # 5. Optional RFM insight
    if segment_sum is not None and not segment_sum.empty:
        risk = segment_sum[segment_sum["segment"] == "At-Risk Customers"]
        high = segment_sum[segment_sum["segment"] == "High-Value Customers"]
        if not risk.empty:
            risk_row = risk.iloc[0]
            high_note = ""
            if not high.empty:
                h = high.iloc[0]
                high_note = f" High-Value Customers number {int(h['customer_count'])} and contribute {h['revenue_share_pct']:.1f}% of revenue."
            recs.append(
                Recommendation(
                    title="Re-engage At-Risk customers using RFM signals",
                    category="Retention (Optional RFM)",
                    evidence=(
                        f"RFM identifies {int(risk_row['customer_count'])} At-Risk customers with average "
                        f"recency of {risk_row['avg_recency_days']:.0f} days and {fmt(risk_row['total_revenue'])} "
                        f"historical revenue.{high_note}"
                    ),
                    impact="Win-back offers can recover lapsed spend before these customers churn permanently.",
                    action="Trigger a time-limited win-back discount and feedback survey to this segment; monitor reactivation rate.",
                    priority="Medium",
                )
            )

    return [asdict(r) for r in recs]
