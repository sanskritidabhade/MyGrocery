# E-Commerce Data Warehouse — Olist Brazilian Sales Analysis

This project takes 112,650 raw transaction records from the Olist Brazilian e-commerce dataset,
runs them through a Python ETL pipeline, loads the clean data into a star schema, and produces
a 5-page Power BI report with regional, temporal, and product-level breakdowns. It was built to
practice end-to-end data engineering: schema design, automated data validation, SQL analysis,
and translating query results into plain-language findings.

---

## Schema (Star)

```
                        dim_date
                           |
dim_customer ---- fact_sales ---- dim_product
                    |    |
              dim_region  dim_store

                fact_returns
               /     |      \
        dim_customer dim_date dim_region
```

**Dimension tables (5):** `dim_date`, `dim_customer`, `dim_product`, `dim_store`, `dim_region`

**Fact tables (2):** `fact_sales` (111,041 rows), `fact_returns` (6 rows)

`dim_region` maps Brazil's 27 states to 5 geographic regions: Norte, Nordeste, Centro-Oeste,
Sudeste, and Sul.

---

## How to Run the Pipeline

**Prerequisites:** Python 3.10+, Kaggle API credentials in `~/.kaggle/kaggle.json`

```bash
# 1. Clone the repo and create a virtual environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Download the raw dataset
kaggle datasets download -d olistbr/brazilian-ecommerce --unzip -p data/raw/

# 3. Run the ETL
python3 etl/run_pipeline.py
```

The pipeline prints a summary to stdout showing rows loaded per table, null reduction
percentage, and pass/fail status for all 14 validation rules.

---

## SQL Queries

Five analytical queries in `sql/queries/` answer specific business questions:

| File | Question |
|---|---|
| `01_revenue_by_region.sql` | Which region generates the most revenue and orders? |
| `02_monthly_sales_trend.sql` | How did revenue and order volume change month over month? |
| `03_top_product_categories.sql` | Which product categories drive the most revenue and volume? |
| `04_avg_delivery_time.sql` | How does freight cost vary by region as a share of order price? |
| `05_return_rate_by_category.sql` | What is the return/cancellation rate by region? |

To run any query against the local warehouse:

```bash
sqlite3 data/warehouse.db < sql/queries/01_revenue_by_region.sql
```

---

## Power BI Report

Data source: CSVs in `powerbi/exports/` (one per table). Instructions for building each
page in Power BI Desktop are in `powerbi/setup_guide.md`. Preview PNGs of each page are
in `powerbi/previews/`.

- **Page 1 — Executive Overview:** KPI cards: total revenue, total orders, avg order value, unique customers
- **Page 2 — Sales Trends:** Monthly revenue and order-count line charts with year/month slicers
- **Page 3 — Product Performance:** Revenue by category bar chart, top-10 table, category slicer
- **Page 4 — Regional Breakdown:** Revenue share donut, orders by region/state, region slicer
- **Page 5 — Operations:** Average freight cost by region, freight as % of order price

---

## Findings

See [reports/findings_summary.md](reports/findings_summary.md) for a plain-language summary
of four key findings for a non-technical audience.

---

## Tech Stack

- **Python:** pandas, SQLAlchemy, matplotlib, nbformat
- **Database:** SQLite (warehouse.db) with MySQL-compatible DDL in `sql/create_schema.sql`
- **BI:** Power BI Desktop (CSV data source, star schema relationships)
- **Dataset:** [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0)
