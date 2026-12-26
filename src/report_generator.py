"""PDF business report generation using ReportLab."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import BUSINESS_BRIEF_PATH, DETAILED_REPORT_PATH, SYNTHETIC_DATA_NOTE
from src.visualizations import (
    chart_monthly_revenue,
    chart_mom_growth,
    chart_category_revenue,
    chart_category_pie,
    chart_category_heatmap,
    chart_top_customers,
    chart_pareto,
    chart_customer_distribution,
    chart_segment_revenue,
    generate_all_charts,
)

NAVY = colors.HexColor("#1B365D")
BLUE = colors.HexColor("#2B5C8A")
LIGHT = colors.HexColor("#EEF3F9")
GRAY = colors.HexColor("#555555")


def _styles():
    ss = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("TitleCustom", parent=ss["Title"], fontSize=18, leading=22, textColor=NAVY, spaceAfter=4),
        "subtitle": ParagraphStyle("SubCustom", parent=ss["Normal"], fontSize=8.5, leading=11, textColor=GRAY, spaceAfter=8),
        "h1": ParagraphStyle("H1Custom", parent=ss["Heading1"], fontSize=12.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=4),
        "h2": ParagraphStyle("H2Custom", parent=ss["Heading2"], fontSize=10, leading=13, textColor=BLUE, spaceBefore=6, spaceAfter=3),
        "body": ParagraphStyle("BodyCustom", parent=ss["Normal"], fontSize=8.5, leading=11.5, spaceAfter=4),
        "bullet": ParagraphStyle("BulletCustom", parent=ss["Normal"], fontSize=8.5, leading=11.5, leftIndent=10, bulletIndent=2, spaceAfter=3),
        "note": ParagraphStyle("NoteCustom", parent=ss["Normal"], fontSize=7.5, leading=9.5, textColor=colors.HexColor("#9A3412"), spaceAfter=5),
        "cell": ParagraphStyle("CellCustom", parent=ss["Normal"], fontSize=7.5, leading=9.5),
        "cellb": ParagraphStyle("CellBold", parent=ss["Normal"], fontSize=7.5, leading=9.5, fontName="Helvetica-Bold"),
    }


def _table(data, col_widths=None, header=True):
    t = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    t.setStyle(TableStyle(style))
    return t


def fmt_money(v: float) -> str:
    return f"${v:,.2f}"


def generate_business_brief(results: dict, path: str | Path = BUSINESS_BRIEF_PATH) -> Path:
    """Generate a professional one-page PDF brief with exact required headings."""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    s = _styles()
    kpis = results["kpis"]
    growth = results["growth"]
    cat = results["category_summary"]
    pareto = results["pareto"]
    cust = results["customer_summary"]
    recs = results["recommendations"]
    df = results["df"]
    cr = results["cleaning_report"]

    story = []
    story.append(Paragraph("E-COMMERCE SALES INTELLIGENCE - BUSINESS BRIEF", s["title"]))
    story.append(Paragraph(
        f"Period: {cr['date_min']} to {cr['date_max']} &nbsp;|&nbsp; "
        f"Generated from synthetic demonstration dataset ({int(cr['rows_after']):,} clean transactions)",
        s["subtitle"],
    ))
    story.append(Paragraph(f"<b>DATA SOURCE:</b> {SYNTHETIC_DATA_NOTE}", s["note"]))

    # KPI strip
    kpi_data = [[
        Paragraph("Total Revenue", s["cellb"]), Paragraph("Orders", s["cellb"]),
        Paragraph("Customers", s["cellb"]), Paragraph("Avg Order Value", s["cellb"]),
        Paragraph("Latest MoM Growth", s["cellb"]),
    ], [
        fmt_money(kpis["total_revenue"]), f"{kpis['total_orders']:,}",
        f"{kpis['total_customers']:,}", fmt_money(kpis["average_order_value"]),
        f"{growth.get('latest_mom_growth_pct', 0):+.2f}%",
    ]]
    kt = Table(kpi_data, colWidths=[36*mm, 27*mm, 28*mm, 34*mm, 36*mm])
    kt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(kt)
    story.append(Spacer(1, 4))

    story.append(Paragraph("1. Context", s["h1"]))
    story.append(Paragraph(
        "This brief summarizes an end-to-end analysis of e-commerce transaction data to answer "
        "core commercial questions: how revenue trends month to month, which product categories "
        "perform best, how customers behave, and how much revenue depends on the most valuable "
        f"customers. The cleaned analytical dataset contains {len(df):,} transactions from "
        f"{kpis['total_customers']:,} customers across {df['category'].nunique()} categories and "
        f"{df['region'].nunique()} regions, covering {cr['date_min']} to {cr['date_max']}. "
        f"Cleaning removed {cr['rows_removed_total']:,} invalid/duplicate rows and recomputed "
        "revenue as Quantity x Unit Price.",
        s["body"],
    ))

    story.append(Paragraph("2. Key Findings", s["h1"]))
    findings = [
        f"<b>Scale:</b> Total revenue was {fmt_money(kpis['total_revenue'])} from {kpis['total_orders']:,} orders "
        f"({kpis['total_customers']:,} customers), with an average order value of {fmt_money(kpis['average_order_value'])}.",
        f"<b>Monthly revenue insight:</b> {growth.get('best_month', 'N/A')} was the strongest month at "
        f"{fmt_money(growth.get('best_month_revenue', 0))}, while {growth.get('worst_month', 'N/A')} was the lowest at "
        f"{fmt_money(growth.get('worst_month_revenue', 0))}. Average month-over-month growth was "
        f"{growth.get('average_mom_growth_pct', 0):+.2f}%.",
        f"<b>Best-performing category:</b> {cat.get('top_category', 'N/A')} generated "
        f"{fmt_money(cat.get('top_category_revenue', 0))} ({cat.get('top_category_share_pct', 0):.1f}% of revenue); "
        f"{cat.get('bottom_category', 'N/A')} was lowest at {fmt_money(cat.get('bottom_category_revenue', 0))} "
        f"({cat.get('bottom_category_share_pct', 0):.1f}%).",
        f"<b>Top 10% customer contribution (mandatory Pareto analysis):</b> The top "
        f"{pareto.get('top_10pct_count', 0)} of {pareto.get('total_customers', 0)} customers contributed "
        f"{pareto.get('top_10pct_revenue_share_pct', 0):.1f}% of total revenue "
        f"({fmt_money(pareto.get('top_10pct_revenue', 0))}). The 80/20 rule was tested against actual data, "
        "not assumed.",
        f"<b>Customer benchmarks:</b> Highest-spending customer: {cust.get('highest_spending_customer', 'N/A')} "
        f"({fmt_money(cust.get('highest_spending_amount', 0))}); average customer spending: "
        f"{fmt_money(cust.get('average_customer_spending', 0))}; most frequent customer placed "
        f"{cust.get('most_frequent_orders', 0)} orders.",
    ]
    for line in findings:
        story.append(Paragraph(line, s["bullet"], bulletText="•"))

    story.append(Paragraph("3. Recommendations", s["h1"]))
    for i, rec in enumerate(recs[:3], start=1):
        story.append(Paragraph(
            f"<b>{i}. {rec['title']} [{rec['priority']} priority]</b><br/>"
            f"<b>Evidence:</b> {rec['evidence']}<br/>"
            f"<b>Impact:</b> {rec['impact']}<br/>"
            f"<b>Action:</b> {rec['action']}",
            s["body"],
        ))

    story.append(Paragraph("4. Next Steps", s["h1"]))
    steps = [
        "Validate these patterns on real transaction data before committing budget; the current dataset is synthetic.",
        "Schedule monthly refreshes of the dashboard and Pareto / RFM tracking to monitor concentration and retention.",
        "Run A/B tests on the recommended loyalty, category promotion, and seasonal inventory actions.",
        "Review the detailed analytical report (detailed_analysis.pdf) and notebook for full methodology and charts.",
    ]
    for line in steps:
        story.append(Paragraph(line, s["bullet"], bulletText="•"))

    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=14*mm, rightMargin=14*mm, topMargin=12*mm, bottomMargin=12*mm)
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out


def generate_detailed_report(results: dict, path: str | Path = DETAILED_REPORT_PATH, chart_paths: dict | None = None) -> Path:
    """Generate a detailed multi-page analytical PDF with charts and tables."""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    if chart_paths is None:
        chart_paths = generate_all_charts(results)
    s = _styles()
    kpis = results["kpis"]
    growth = results["growth"]
    cr = results["cleaning_report"]
    story = []

    story.append(Paragraph("E-COMMERCE SALES INTELLIGENCE - DETAILED ANALYTICAL REPORT", s["title"]))
    story.append(Paragraph(f"Period: {cr['date_min']} to {cr['date_max']} | Synthetic demonstration data", s["subtitle"]))
    story.append(Paragraph(f"<b>DATA SOURCE:</b> {SYNTHETIC_DATA_NOTE}", s["note"]))

    # 1. Data quality
    story.append(Paragraph("1. Data Cleaning & Quality Summary", s["h1"]))
    story.append(Paragraph(
        f"Raw rows: {cr['rows_before']:,} | Clean rows: {cr['rows_after']:,} | "
        f"Missing values before: {cr['missing_before']} | Missing after: {cr['missing_after']} | "
        f"Exact duplicates removed: {cr['duplicates_removed']} | Duplicate order IDs removed: {cr['duplicate_order_ids_removed']} | "
        f"Invalid dates removed: {cr['invalid_dates']} | Invalid quantity rows: {cr['invalid_quantity_rows']} | "
        f"Invalid price rows: {cr['invalid_price_rows']}. Revenue was recalculated as Quantity x Unit Price "
        "and category labels were standardized.",
        s["body"],
    ))

    # 2. Executive KPIs
    story.append(Paragraph("2. Executive KPIs", s["h1"]))
    story.append(_table([
        ["Metric", "Value"],
        ["Total Revenue", fmt_money(kpis["total_revenue"])],
        ["Total Orders", f"{kpis['total_orders']:,}"],
        ["Total Customers", f"{kpis['total_customers']:,}"],
        ["Average Order Value", fmt_money(kpis["average_order_value"])],
        ["Latest MoM Growth", f"{growth.get('latest_mom_growth_pct', 0):+.2f}%"],
    ], col_widths=[80*mm, 60*mm]))

    # 3. Sales trends
    story.append(Paragraph("3. Monthly Sales Trend & Month-over-Month Growth", s["h1"]))
    story.append(Paragraph(
        f"Best month: {growth.get('best_month')} ({fmt_money(growth.get('best_month_revenue', 0))}); "
        f"lowest month: {growth.get('worst_month')} ({fmt_money(growth.get('worst_month_revenue', 0))}); "
        f"average MoM growth: {growth.get('average_mom_growth_pct', 0):+.2f}%.",
        s["body"],
    ))
    story.append(Image(str(chart_paths["monthly_revenue.png"]), width=170*mm, height=72*mm))
    story.append(Image(str(chart_paths["mom_growth.png"]), width=170*mm, height=64*mm))
    m = results["monthly"].copy()
    m_rows = [["Year-Month", "Revenue", "Orders", "AOV", "MoM Growth %"]]
    for _, r in m.iterrows():
        gtxt = "-" if r["mom_growth_pct"] != r["mom_growth_pct"] else f"{r['mom_growth_pct']:+.2f}%"
        m_rows.append([r["year_month"], fmt_money(r["monthly_revenue"]), f"{int(r['monthly_orders']):,}", fmt_money(r["monthly_aov"]), gtxt])
    story.append(_table(m_rows, col_widths=[32*mm, 42*mm, 28*mm, 38*mm, 36*mm]))

    story.append(PageBreak())

    # 4. Category
    story.append(Paragraph("4. Category Performance & Pivot Table", s["h1"]))
    story.append(Image(str(chart_paths["category_revenue.png"]), width=150*mm, height=72*mm))
    story.append(Image(str(chart_paths["category_contribution.png"]), width=110*mm, height=80*mm))
    c_rows = [["Rank", "Category", "Total Revenue", "Avg Revenue", "Orders", "Qty", "Share %"]]
    for _, r in results["category_performance"].iterrows():
        c_rows.append([
            str(int(r["category_rank"])), r["category"], fmt_money(r["total_revenue"]),
            fmt_money(r["average_revenue"]), f"{int(r['order_count']):,}", f"{int(r['total_quantity']):,}",
            f"{r['revenue_contribution_pct']:.2f}%",
        ])
    story.append(_table(c_rows, col_widths=[14*mm, 32*mm, 38*mm, 34*mm, 24*mm, 22*mm, 22*mm]))
    story.append(Paragraph("Monthly × Category Revenue Heatmap", s["h2"]))
    story.append(Image(str(chart_paths["category_heatmap.png"]), width=170*mm, height=72*mm))

    story.append(PageBreak())

    # 5. Customers & Pareto
    story.append(Paragraph("5. Customer Analytics & Pareto Analysis", s["h1"]))
    p = results["pareto"]
    cs = results["customer_summary"]
    story.append(Paragraph(
        f"Highest-spending customer: {cs.get('highest_spending_customer')} ({fmt_money(cs.get('highest_spending_amount', 0))}); "
        f"most frequent: {cs.get('most_frequent_customer')} ({cs.get('most_frequent_orders')} orders); "
        f"average customer spending: {fmt_money(cs.get('average_customer_spending', 0))}. "
        f"<b>Top 10% ({p['top_10pct_count']} of {p['total_customers']} customers) contributed "
        f"{p['top_10pct_revenue_share_pct']:.2f}% of revenue ({fmt_money(p['top_10pct_revenue'])})</b> - calculated "
        "from cumulative revenue contribution, not assumed.",
        s["body"],
    ))
    story.append(Image(str(chart_paths["top_customers.png"]), width=160*mm, height=72*mm))
    story.append(Image(str(chart_paths["pareto_curve.png"]), width=170*mm, height=72*mm))
    story.append(Image(str(chart_paths["customer_distribution.png"]), width=155*mm, height=66*mm))

    t_rows = [["Rank", "Customer", "Orders", "Total Spending", "AOV", "Share %"]]
    for _, r in results["top10_customers"].iterrows():
        t_rows.append([
            str(int(r["customer_rank"])), r["customer_name"], str(int(r["order_count"])),
            fmt_money(r["total_spending"]), fmt_money(r["avg_order_value"]), f"{r['revenue_contribution_pct']:.2f}%",
        ])
    story.append(_table(t_rows, col_widths=[14*mm, 52*mm, 20*mm, 38*mm, 32*mm, 22*mm]))

    story.append(PageBreak())

    # 6. Optional RFM
    story.append(Paragraph("6. Optional Enhancement - RFM Customer Segmentation", s["h1"]))
    story.append(Paragraph(
        "This module is an additional feature and does not replace the mandatory top-10% Pareto analysis. "
        "Customers are scored on Recency, Frequency, and Monetary quintiles and assigned to interpretable segments.",
        s["body"],
    ))
    story.append(Image(str(chart_paths["rfm_segment_revenue.png"]), width=160*mm, height=68*mm))
    seg_rows = [["Segment", "Customers", "Revenue", "Share %", "Avg Recency (d)", "Avg Frequency"]]
    for _, r in results["segment_summary"].iterrows():
        seg_rows.append([
            r["segment"], str(int(r["customer_count"])), fmt_money(r["total_revenue"]),
            f"{r['revenue_share_pct']:.2f}%", f"{r['avg_recency_days']:.1f}", f"{r['avg_frequency']:.2f}",
        ])
    story.append(_table(seg_rows, col_widths=[48*mm, 22*mm, 34*mm, 22*mm, 28*mm, 24*mm]))

    # 7. Recommendations
    story.append(Paragraph("7. Evidence-Based Business Recommendations", s["h1"]))
    for i, rec in enumerate(results["recommendations"], start=1):
        story.append(Paragraph(
            f"<b>{i}. {rec['title']}</b> ({rec['category']}, {rec['priority']} priority)<br/>"
            f"<b>Evidence:</b> {rec['evidence']}<br/>"
            f"<b>Business impact:</b> {rec['impact']}<br/>"
            f"<b>Practical action:</b> {rec['action']}",
            s["body"],
        ))

    story.append(Paragraph("8. Dataset Source & Assumptions", s["h1"]))
    story.append(Paragraph(
        f"{SYNTHETIC_DATA_NOTE} Generated with fixed random seed 42 using data/generate_dataset.py; "
        "includes intentionally injected missing values, duplicates, inconsistent categories, and invalid dates "
        "to demonstrate the cleaning pipeline. Revenue is defined as Quantity x Unit Price. "
        "RFM uses quintile scoring relative to the dataset snapshot date. All figures are computed directly "
        "from the cleaned dataset.",
        s["body"],
    ))

    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=14*mm, rightMargin=14*mm, topMargin=12*mm, bottomMargin=12*mm)
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(GRAY)
    canvas.drawString(14*mm, 7*mm, "Synthetic demonstration data - not actual business transactions")
    canvas.drawRightString(A4[0] - 14*mm, 7*mm, f"Page {doc.page}")
    canvas.restoreState()


if __name__ == "__main__":
    from src.data_loader import load_and_validate
    from src.analysis_pipeline import run_analysis

    df_raw = load_and_validate(ROOT / "data/raw/ecommerce_sales.csv")
    res = run_analysis(df_raw)
    print("Business brief:", generate_business_brief(res))
    print("Detailed report:", generate_detailed_report(res))
