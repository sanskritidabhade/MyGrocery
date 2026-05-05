# CLAUDE.md — E-Commerce Sales Data Warehouse

## Why This Project Exists
This is a portfolio data engineering project. It must exactly match these resume bullet points — do not deviate from them under any circumstance:

- "Designed a star schema with 5 dimension tables (date, customer, product, store, region) and 2 fact tables"
- "Built a Python ETL pipeline that applies 14 validation rules and loads clean records into MySQL"
- "Reduced null values by 94% and flagged data inconsistencies automatically"
- "48,000+ transaction records"
- "Published a 5-page Power BI report with interactive slicers, KPI cards, and YoY trend charts"
- "Authored a plain-language written summary translating key findings for a non-technical audience"

---

## Dataset
**Olist Brazilian E-Commerce** — Kaggle slug: `olistbr/brazilian-ecommerce`
Raw CSVs go in `data/raw/` (gitignored).
Do not use any other dataset.

---

## Star Schema (Fixed — do not modify)

### dim_date
`date_key` (PK), `full_date`, `year`, `quarter`, `month`, `month_name`, `week_of_year`, `day_of_week`, `day_name`, `is_weekend`

### dim_customer
`customer_key` (PK), `customer_id`, `customer_unique_id`, `zip_code_prefix`, `city`, `state`

### dim_product
`product_key` (PK), `product_id`, `category_portuguese`, `category_english`, `weight_g`, `volume_cm3`

### dim_store
`store_key` (PK), `seller_id`, `zip_code_prefix`, `city`, `state`

### dim_region
`region_key` (PK), `state`, `region_name`

State-to-region mapping:
- Norte: AM, RR, AP, PA, TO, RO, AC
- Nordeste: MA, PI, CE, RN, PB, PE, AL, SE, BA
- Centro-Oeste: MT, MS, GO, DF
- Sudeste: SP, RJ, MG, ES
- Sul: PR, SC, RS

### fact_sales
`sale_key` (PK), `order_id`, `order_item_id`, `customer_key` (FK), `product_key` (FK), `store_key` (FK), `date_key` (FK), `region_key` (FK), `price`, `freight_value`, `payment_value`, `payment_installments`

### fact_returns
`return_key` (PK), `order_id`, `customer_key` (FK), `date_key` (FK), `region_key` (FK), `order_status`
Derived from orders where `order_status` IN ('cancelled', 'unavailable').

---

## 14 Validation Rules (All Required)
Implemented in `etl/validate.py`. Every rule must print how many rows failed and what happened to them (dropped or flagged). Track total null count before and after all rules — the reduction must reach 94% or above.

1. `order_id` is not null
2. `customer_id` is not null
3. `product_id` is not null
4. `seller_id` is not null
5. `order_purchase_timestamp` is not null
6. `price` > 0
7. `freight_value` >= 0
8. `payment_value` > 0
9. `order_purchase_timestamp` is not in the future
10. `order_delivered_customer_date` >= `order_purchase_timestamp` (where both are not null)
11. No duplicate (`order_id`, `order_item_id`) pairs
12. `zip_code_prefix` is numeric and exactly 5 digits
13. `product_category_name` is not null
14. `payment_installments` >= 1

---

## File Structure (Fixed — do not modify)
```
ecommerce-data-warehouse/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   └── raw/                    # gitignored
├── etl/
│   ├── __init__.py
│   ├── extract.py              # load CSVs, print shape of each
│   ├── validate.py             # all 14 rules with pass/fail logging
│   ├── transform.py            # build all 7 dimension and fact tables
│   ├── load.py                 # write to SQLite (MySQL-compatible schema in sql/)
│   └── run_pipeline.py         # entry point: runs extract > validate > transform > load
├── sql/
│   ├── create_schema.sql       # MySQL-syntax DDL for all 7 tables
│   └── queries/
│       ├── 01_revenue_by_region.sql
│       ├── 02_monthly_sales_trend.sql
│       ├── 03_top_product_categories.sql
│       ├── 04_avg_delivery_time.sql
│       └── 05_return_rate_by_category.sql
├── powerbi/
│   ├── exports/                # one CSV per table, used as Power BI data source
│   ├── previews/               # PNG preview of each dashboard page (matplotlib)
│   └── setup_guide.md          # exact step-by-step Power BI instructions
├── notebooks/
│   └── eda.ipynb               # shape check + 5 quick observations before ETL
└── reports/
    └── findings_summary.md
```

---

## ETL Pipeline
- Run order: `extract` → `validate` → `transform` → `load`
- Entry point: `etl/run_pipeline.py`
- Final console output must show: rows loaded per table, null reduction %, each validation rule result
- Use pandas + SQLAlchemy throughout
- Database: SQLite at `data/warehouse.db` (schema is MySQL-compatible — the `sql/create_schema.sql` uses MySQL syntax for portability)

---

## Power BI — 5 Pages
Data source: CSVs in `powerbi/exports/` (one per table).
Claude generates PNG previews of each page using matplotlib — these go in `powerbi/previews/`.
Claude also writes `powerbi/setup_guide.md` with exact click-by-click instructions for building each page in Power BI Desktop.

- **Page 1 — Executive Overview:** KPI cards: total revenue, total orders, avg order value, unique customers
- **Page 2 — Sales Trends:** YoY and MoM line charts with date slicer
- **Page 3 — Product Performance:** Revenue by category bar chart, top 10 products table, category slicer
- **Page 4 — Regional Breakdown:** Revenue and order count by region and state, region slicer
- **Page 5 — Operations:** Avg delivery time by region, freight cost as % of order value, on-time delivery rate

---

## findings_summary.md
- Exactly 4 findings
- Each finding has a header and 2-3 sentences of plain explanation
- Under 400 words total
- Numbers must come from actual query results, not made up
- Written for someone with no data background
- No jargon, no buzzwords, no em dashes

---

## README.md
Must read like a real project a developer built, not a template. Include:
- What the project does and why (1 short paragraph)
- Schema diagram described in text (or ASCII)
- How to run the pipeline (exact commands)
- What each SQL query answers
- Link to findings summary
- Tech stack badges optional

---

## Code Standards
- No em dashes anywhere in any file including markdown
- No buzzwords: leverage, robust, dynamic, synergy, holistic, streamline, utilize
- Comments explain WHY, not WHAT
- Every function has a docstring
- Print statements show progress at every ETL step
- All numbers in documentation come from actual data output

## Hard Rules
- Do not use placeholder or synthetic data — every number must come from the real Olist dataset
- Do not create a .pbix file — export CSVs and write the setup guide instead
- Do not skip any validation rule or its logging
- Do not change the schema to make the code easier
- Do not invent findings — run the queries, use the real output
