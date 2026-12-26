"""Shared analysis pipeline used by dashboard, reports, and notebook.

Keeping one source of truth guarantees identical numbers everywhere.
"""

from __future__ import annotations

import pandas as pd

from src.data_cleaning import clean_dataset
from src.feature_engineering import engineer_features
from src.sales_analysis import compute_kpis, monthly_sales, monthly_growth_summary, yearly_sales, overall_growth_pct
from src.category_analysis import category_performance, monthly_category_pivot, category_summary
from src.customer_analysis import customer_metrics, top_n_customers, pareto_analysis, customer_summary
from src.rfm_analysis import build_rfm, segment_summary
from src.recommendation_engine import generate_recommendations


def run_analysis(raw_df: pd.DataFrame) -> dict:
    """Run cleaning, feature engineering, all analyses, and recommendations."""
    clean_df, cleaning_report = clean_dataset(raw_df)
    df = engineer_features(clean_df)

    kpis = compute_kpis(df)
    monthly = monthly_sales(df)
    growth = monthly_growth_summary(monthly)
    growth["latest_mom_growth_pct"] = overall_growth_pct(monthly)
    yearly = yearly_sales(df)

    cat_perf = category_performance(df)
    cat_pivot = monthly_category_pivot(df)
    cat_summary = category_summary(cat_perf)

    cust_metrics = customer_metrics(df)
    top10 = top_n_customers(cust_metrics, 10)
    pareto = pareto_analysis(cust_metrics)
    cust_summary = customer_summary(cust_metrics, pareto)

    rfm = build_rfm(df)
    seg_summary = segment_summary(rfm)

    recommendations = generate_recommendations(
        kpis=kpis,
        monthly=monthly,
        growth=growth,
        category_perf=cat_perf,
        category_summary=cat_summary,
        customer_summary=cust_summary,
        pareto=pareto,
        segment_sum=seg_summary,
    )

    return {
        "df": df,
        "cleaning_report": cleaning_report,
        "kpis": kpis,
        "monthly": monthly,
        "growth": growth,
        "yearly": yearly,
        "category_performance": cat_perf,
        "category_pivot": cat_pivot,
        "category_summary": cat_summary,
        "customer_metrics": cust_metrics,
        "top10_customers": top10,
        "pareto": pareto,
        "customer_summary": cust_summary,
        "rfm": rfm,
        "segment_summary": seg_summary,
        "recommendations": recommendations,
    }
