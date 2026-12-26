# E-COMMERCE SALES INTELLIGENCE & CUSTOMER ANALYTICS

**InternCircle Data Science & AI Project 03 — Customer Churn / Sales Trend Analysis**

> **DATA DISCLAIMER:** The bundled dataset is **100% synthetic**, generated reproducibly with a fixed random seed (`42`) for educational and demonstration purposes only. It **does not** represent actual business transactions. Use the CSV upload feature to analyze your own data.

---

## 1. Project Overview

A complete, end-to-end analytical system that turns raw e-commerce transaction records into validated KPIs, monthly sales trends, category performance, customer insights, a mandatory top-10% Pareto analysis, an optional RFM segmentation module, evidence-based business recommendations, an interactive 7-page Streamlit dashboard, and professional PDF reports.

Every number shown in the **Jupyter Notebook**, the **Streamlit Dashboard**, and the **PDF Reports** is produced by the same shared analytical modules in `src/`, guaranteeing full consistency.

## 2. Problem Statement

E-commerce teams accumulate large volumes of order data, but raw tables do not directly answer commercial questions. Duplicates, missing fields, invalid dates, misspelled categories, and inconsistent revenue calculations can silently distort reports. Decision-makers need a trustworthy pipeline that answers:

- Is revenue growing, and how does it move month over month?
- Which months and product categories drive or lag revenue?
- Who are the most valuable customers, and how concentrated is revenue?
- Which practical actions are supported by calculated evidence?

## 3. Project Objectives

1. Generate a realistic, reproducible synthetic transaction dataset (8,015 raw rows) and support user CSV uploads with automatic schema validation.
2. Clean and preprocess data with before-and-after quality summaries.
3. Engineer calendar and revenue/customer features.
4. Analyze monthly revenue, orders, AOV, and month-over-month growth (`pct_change()`).
5. Analyze category performance with `GroupBy` and `Month × Category` pivot tables.
6. Analyze customer spending, top customers, cumulative revenue contribution, and the **actual** top-10% revenue share (Pareto).
7. Add an **optional, clearly separated** RFM customer segmentation module.
8. Generate automated, metric-backed business recommendations.
9. Deliver a 7-page interactive Streamlit dashboard and two PDF reports (one-page business brief + detailed analytical report).
10. Validate everything with automated unit tests and a fully executable notebook.

## 4. Features

### Mandatory (InternCircle Project 03)
| Feature | Where |
|---|---|
| Synthetic dataset generation (fixed seed) + custom CSV upload | `data/generate_dataset.py`, `app.py`, Data Explorer |
| Column validation & friendly errors | `src/data_loader.py` |
| Cleaning pipeline with before/after summaries | `src/data_cleaning.py` |
| Date + revenue + customer feature engineering | `src/feature_engineering.py` |
| Monthly revenue, orders, AOV, MoM growth, best/worst month, yearly comparison | `src/sales_analysis.py`, Sales Analytics |
| Category revenue, average revenue, orders, quantity, contribution %, rank, pivot table | `src/category_analysis.py`, Category Analytics |
| Customer spending, rankings, top 10, cumulative revenue, top-10% Pareto | `src/customer_analysis.py`, Customer Analytics |
| Evidence-based recommendation engine (≥ 3 recommendations) | `src/recommendation_engine.py`, Business Recommendations |
| 7-page interactive dashboard with filters, tooltips, CSV download | `app.py`, `dashboard/*` |
| One-page business brief + detailed analytical PDF | `src/report_generator.py` |
| Executable 17-section notebook | `notebooks/ecommerce_sales_analysis.ipynb` |

### Optional Enhancements (do not replace mandatory analysis)
- **RFM customer segmentation** (`src/rfm_analysis.py`, "Customer Segmentation (Optional)" page) — Recency, Frequency, Monetary quintile scoring with interpretable segments.
- Global sidebar filters (date range, categories, regions), dataset upload anywhere, processed CSV export, Matplotlib PNG exports, and unit test suite.

## 5. Technology Stack

- **Python 3.10+** (developed on Python 3.13)
- **Data:** Pandas, NumPy
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Machine Learning / Statistics:** Scikit-learn installed (RFM uses transparent quintile scoring; no black-box model required)
- **Dashboard:** Streamlit
- **Reporting:** ReportLab
- **Notebook & Testing:** Jupyter (nbformat/nbconvert), pytest

## 6. Dataset Information

`data/raw/ecommerce_sales.csv` — **Synthetic data, seed = 42**, 8,015 raw rows, 11 columns:

`order_id`, `order_date`, `customer_id`, `customer_name`, `category`, `product_name`, `quantity`, `unit_price`, `amount`, `payment_method`, `region`

- **Date range:** 2023-01-01 to 2024-12-31 (seasonality: Nov/Dec peaks)
- **Categories:** Electronics, Fashion, Home, Books, Sports, Beauty
- **Regions:** North, South, East, West, Central
- **Behavior patterns:** VIP (~10%), Regular, Occasional customer purchasing profiles produce a realistic revenue concentration.
- **Intentional quality issues injected for the cleaning demo:** 26 missing values, 15 duplicate rows, 30 inconsistent category labels, 5 invalid dates, 6 invalid quantities/prices.

After cleaning: **7,984 rows**, 663 unique customers, zero missing values, zero duplicates, revenue recomputed as `quantity × unit_price`.

### Uploading your own CSV
Required columns (case-insensitive aliases such as `Date`, `Qty`, `Price`, `Total` are auto-normalized):

```
order_id, order_date, customer_id, customer_name, category, product_name,
quantity, unit_price, amount, payment_method, region
```

Unsupported formats or missing columns produce a clear error listing the missing fields.

## 7. Project Architecture

```
.
├── app.py                          # Streamlit entry point (7 pages, global upload/filters)
├── config.py                       # Paths, schema, categories, seed, disclaimers
├── requirements.txt
├── README.md
├── data/
│   ├── generate_dataset.py         # Reproducible synthetic dataset generator
│   ├── raw/ecommerce_sales.csv     # Raw synthetic data
│   └── processed/cleaned_sales.csv # Cleaned analytical dataset
├── notebooks/
│   └── ecommerce_sales_analysis.ipynb  # 17 sections, executed with real outputs
├── src/
│   ├── data_loader.py              # CSV loading, alias normalization, validation
│   ├── data_cleaning.py            # Cleaning & before/after quality report
│   ├── feature_engineering.py      # Date, revenue, customer features
│   ├── sales_analysis.py           # KPIs, monthly, MoM growth, yearly
│   ├── category_analysis.py        # GroupBy metrics + Month×Category pivot
│   ├── customer_analysis.py        # Customer metrics + Pareto cumulative curve
│   ├── rfm_analysis.py             # Optional RFM segmentation
│   ├── recommendation_engine.py    # Evidence-based recommendations
│   ├── analysis_pipeline.py        # Single source of truth for all consumers
│   ├── visualizations.py           # Matplotlib/Seaborn chart exports
│   └── report_generator.py         # One-page brief + detailed analytical PDF
├── dashboard/
│   ├── common.py                   # Theme, filters, upload, cached analysis
│   ├── overview.py                 # Page 1: Executive Overview
│   ├── sales.py                    # Page 2: Sales Analytics
│   ├── categories.py               # Page 3: Category Analytics
│   ├── customers.py                # Page 4: Customer Analytics & Pareto
│   ├── segmentation.py             # Page 5: RFM Segmentation (Optional)
│   ├── recommendations.py          # Page 6: Business Recommendations
│   └── data_explorer.py            # Page 7: Data Explorer
├── reports/
│   ├── business_brief.pdf          # 1-page brief (Context / Key Findings / Recommendations / Next Steps)
│   └── detailed_analysis.pdf       # Multi-page report with charts & tables
├── visualizations/                 # 9 analysis charts + dashboard screenshots
└── tests/                          # pytest suite (20 tests)
```

## 8. Installation (Windows PowerShell — Beginner Friendly)

```powershell
# 1. Go to the project folder
cd C:\AI-Workspace\Ecommerce-Sales-Intelligence

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
.\.venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt
```

> If `python` opens the Microsoft Store, install Python 3.10+ from python.org and tick **"Add Python to PATH"**, or use `py -3 -m venv .venv`.

## 9. Execution Instructions

```powershell
# Activate environment (skip if already active)
.\.venv\Scripts\Activate.ps1

# Regenerate the synthetic dataset (optional; fixed seed = 42)
python data/generate_dataset.py

# Launch the interactive dashboard (opens in your browser)
streamlit run app.py
```

Dashboard URL: **http://localhost:8501**

```powershell
# Run all unit tests
python -m pytest -q

# Regenerate PDF reports and chart PNGs
python -m src.report_generator

# Execute the notebook end-to-end
jupyter notebook notebooks/ecommerce_sales_analysis.ipynb
```

## 10. Dashboard Screenshots

Screenshots below are captured from the running dashboard on the synthetic dataset (no fake values):

### Executive Overview
![Executive Overview](visualizations/dashboard_overview.png)

### Customer Analytics & Mandatory Pareto
![Customer Analytics](visualizations/dashboard_customer_analytics.png)

### Charts generated from the analytical pipeline
| Monthly Revenue | Category Contribution | Pareto Curve |
|---|---|---|
| ![Monthly revenue](visualizations/monthly_revenue.png) | ![Category pie](visualizations/category_contribution.png) | ![Pareto](visualizations/pareto_curve.png) |

To capture additional pages locally, open `streamlit run app.py` and click any navigation item in the left sidebar.

## 11. Analytical Methodology

1. **Validation & Cleaning:** normalize schema/aliases → standardize categories → parse mixed date formats (`errors='coerce'`) → drop invalid dates/quantities/prices → resolve canonical customer names → recompute `amount = quantity × unit_price` → remove exact and `order_id` duplicates.
2. **Feature Engineering:** `.dt.year/month/month_name/quarter/weekday/day/to_period('M')`, plus `total_revenue`, `customer_total_spending`, `customer_order_count`, `customer_avg_spending`.
3. **Sales Trends:** `GroupBy('year_month')` for revenue, unique orders, customers, AOV; `pct_change() * 100` for MoM growth; identify best/worst months; optional yearly comparison.
4. **Category Analysis:** `GroupBy('category')` for revenue, average revenue, orders, quantity, contribution %, rank; `pd.pivot_table(values='total_revenue', index='year_month', columns='category', aggfunc='sum')`.
5. **Customer & Pareto:** `GroupBy(['customer_id','customer_name'])` for total spending, order count, AOV, contribution %, rank. Customers ranked by spending; `cumsum()` gives cumulative revenue share; top 10% count = `ceil(0.10 × total_customers)`. **The 80/20 rule is measured, never assumed.**
6. **Optional RFM:** recency (days since last order, reversed), frequency (unique orders), monetary (total spend) scored 1–5 via quintiles into High-Value, Loyal, Potential Loyalists, New, Regular, and At-Risk segments.
7. **Recommendations:** generated from actual computed numbers with evidence, business impact, and practical action.

## 12. Results & Insights (Synthetic Dataset)

| Metric | Calculated Value |
|---|---|
| Total Revenue | **$133,872,542.61** |
| Total Orders | **7,984** |
| Total Customers | **663** |
| Average Order Value | **$16,767.60** |
| Best Month | **2023-12** — $9,097,496.72 |
| Lowest Month | **2023-01** — $3,721,214.49 |
| Average MoM Growth | **+6.84%** |
| Best Category | **Electronics** — $75,461,065.38 (56.37%) |
| Lowest Category | **Books** — $2,882,607.41 (2.15%) |
| **Top 10% Customers (67 of 663)** | **56.59% of revenue ($75,761,747.02)** |
| Highest-Spending Customer | Kiran Verma — $1,890,837.13 |
| Average Customer Spending | $201,919.37 |

**Category breakdown:** Electronics 56.37% · Home 15.23% · Sports 11.61% · Fashion 8.52% · Beauty 6.12% · Books 2.15%.

**Pareto interpretation:** top-10% concentration is substantial (56.59%) but **below 80%** — the 80/20 principle does *not* strictly hold for this synthetic dataset. This is why cumulative contribution is calculated from actual data.

**Optional RFM:** High-Value Customers = 195 customers generating 79.37% of revenue; At-Risk Customers = 191 customers (avg recency 201 days) with $4,809,371.17 historical revenue.

## 13. Business Recommendations (Automatically Generated)

1. **Protect and expand the top 10% customer cohort [High]:** The top 67 of 663 customers (10.1% of the base) generated $75,761,747.02 (56.6% of revenue). Concentrated revenue makes VIP retention high-leverage → launch tiered loyalty, dedicated account support, and personalized re-engagement.
2. **Investigate growth opportunities in Books [Medium]:** Electronics leads at $75,461,065.38 (56.4%) while Books is lowest at $2,882,607.41 (2.1%); median category revenue is $13,473,707.41, a $10,591,100 gap → audit Books pricing, assortment, placement, and cross-category bundles.
3. **Plan inventory and campaigns around seasonal peaks [High]:** 2023-12 reached $9,097,496.72 vs $3,721,214.49 in 2023-01 ($5,376,282.23 difference) → pre-stock top categories 4–6 weeks before peak months and run promotions in slow months.
4. **Increase average order value with cross-category bundles [Low]:** AOV is $16,767.60 across 7,984 orders; a 10% lift would add an estimated $13,387,254.26 at current order volume → introduce "frequently bought together" bundles and free-shipping thresholds.
5. **Re-engage At-Risk customers using RFM signals [Medium, optional RFM]:** 191 At-Risk customers (avg recency 201 days) represent $4,809,371.17 historical revenue → win-back offers and feedback surveys.

## 14. Testing & Validation

```powershell
python -m pytest -q
```

20 tests verify dataset loading & file-like CSV uploads, column validation, date parsing, revenue recalculation, duplicate removal, feature extraction, monthly aggregation, `pct_change()` growth, category GroupBy & pivot tables, customer spending, top-10% Pareto, RFM segments, recommendations, and PDF generation. Dashboard smoke tests also verify all 7 pages render without exceptions and invalid CSV uploads show clear error messages.

## 15. Limitations

- Bundled data is **synthetic**; findings are illustrative, not real business facts.
- Synthetic dates end 2024-12-31; RFM recency is relative to the dataset's last order + 1 day.
- RFM quintile scoring is relative to the current dataset/filter selection and should be recalibrated on production data.
- Streamlit caching is in-process (no external cache/DB); large uploads are limited by local memory.
- Only transaction data is modeled — marketing spend, returns, cancellations, and product costs are not included, so profit/margin is not computed.

## 16. Future Enhancements

- Connect to a live database / scheduled CSV ingestion and add automated monthly report emails.
- Add returns/refunds, margin, and marketing-spend data for cohort ROI and profitability analysis.
- Add forecast models (seasonal ARIMA / Prophet / gradient boosting) for demand planning.
- Persist RFM segments in a warehouse and add churn propensity scoring with Scikit-learn.
- Deploy to Streamlit Community Cloud or a container platform with authentication.
