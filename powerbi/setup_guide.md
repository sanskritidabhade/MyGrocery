# Power BI Desktop Setup Guide

This guide walks through building all 5 report pages in Power BI Desktop using the CSV exports
in `powerbi/exports/`. Each step is click-by-click.

---

## 1. Load the Data

1. Open Power BI Desktop.
2. Click **Home > Get data > Text/CSV**.
3. Navigate to `powerbi/exports/` and select `fact_sales.csv`. Click **Load**.
4. Repeat for every file in `powerbi/exports/`:
   - `dim_date.csv`
   - `dim_customer.csv`
   - `dim_product.csv`
   - `dim_store.csv`
   - `dim_region.csv`
   - `fact_returns.csv`

## 2. Create Relationships (Model View)

Click the **Model** icon on the left sidebar.

Create the following relationships by dragging fields:

| From table | From field | To table | To field | Cardinality |
|---|---|---|---|---|
| fact_sales | date_key | dim_date | date_key | Many-to-one |
| fact_sales | customer_key | dim_customer | customer_key | Many-to-one |
| fact_sales | product_key | dim_product | product_key | Many-to-one |
| fact_sales | store_key | dim_store | store_key | Many-to-one |
| fact_sales | region_key | dim_region | region_key | Many-to-one |
| fact_returns | customer_key | dim_customer | customer_key | Many-to-one |
| fact_returns | region_key | dim_region | region_key | Many-to-one |

---

## Page 1 — Executive Overview

**Goal:** Four KPI cards showing total revenue, total orders, average order value, and unique customers.

1. Right-click the canvas and select **Add page**. Name it "Executive Overview".
2. **Add a Card visual** (from Visualizations pane):
   - Drag `fact_sales[price]` into the **Fields** well.
   - In the Values well, click the dropdown next to `price` and select **Sum**.
   - In the Format pane, set **Display units** to "Millions".
   - Set the card title to "Total Revenue (R$)".
3. Add a second **Card visual**:
   - Drag `fact_sales[order_id]` into Fields.
   - Change aggregation to **Count Distinct**.
   - Title: "Total Orders".
4. Add a third **Card visual**:
   - Drag `fact_sales[payment_value]` into Fields.
   - Change aggregation to **Average**.
   - Title: "Avg Order Value (R$)".
5. Add a fourth **Card visual**:
   - Drag `fact_sales[customer_key]` into Fields.
   - Change aggregation to **Count Distinct**.
   - Title: "Unique Customers".
6. Add a **Date slicer** using `dim_date[full_date]` so viewers can filter by date range.

---

## Page 2 — Sales Trends

**Goal:** Year-over-year and month-over-month line charts with a date slicer.

1. Add a new page named "Sales Trends".
2. Add a **Line chart** visual:
   - X-axis: `dim_date[year]`, `dim_date[month_name]`
   - Y-axis: `fact_sales[price]` (Sum)
   - Title: "Monthly Revenue Trend"
3. Add a second **Line chart** for order volume:
   - X-axis: `dim_date[year]`, `dim_date[month_name]`
   - Y-axis: `fact_sales[order_id]` (Count Distinct)
   - Title: "Monthly Order Count"
4. Add a **Slicer** using `dim_date[year]` (set to Dropdown style) so viewers can filter by year.
5. Add a **Slicer** using `dim_date[month_name]` for month filtering.

---

## Page 3 — Product Performance

**Goal:** Revenue by category bar chart, top-10 products table, category slicer.

1. Add a new page named "Product Performance".
2. Add a **Bar chart** (clustered):
   - Y-axis: `dim_product[category_english]`
   - X-axis: `fact_sales[price]` (Sum)
   - Sort by revenue descending (click the Sort icon in the visual header).
   - Title: "Revenue by Category"
3. Add a **Table visual**:
   - Columns: `dim_product[category_english]`, `fact_sales[price]` (Sum), `fact_sales[order_id]` (Count Distinct)
   - Sort by Sum of price descending.
   - Title: "Top Categories by Revenue"
4. Add a **Slicer** using `dim_product[category_english]` (Dropdown style).

---

## Page 4 — Regional Breakdown

**Goal:** Revenue and order count by region and state, with a region slicer.

1. Add a new page named "Regional Breakdown".
2. Add a **Donut chart** visual:
   - Legend: `dim_region[region_name]`
   - Values: `fact_sales[price]` (Sum)
   - Title: "Revenue Share by Region"
3. Add a **Clustered bar chart**:
   - Y-axis: `dim_region[region_name]`
   - X-axis: `fact_sales[order_id]` (Count Distinct)
   - Title: "Orders by Region"
4. Add a **Clustered bar chart** for state-level detail:
   - Y-axis: `dim_customer[state]`
   - X-axis: `fact_sales[price]` (Sum)
   - Title: "Revenue by State"
5. Add a **Slicer** using `dim_region[region_name]`.

---

## Page 5 — Operations

**Goal:** Average freight value by region, freight as % of order price, on-time delivery rate.

1. Add a new page named "Operations".
2. Add a **Clustered bar chart**:
   - Y-axis: `dim_region[region_name]`
   - X-axis: `fact_sales[freight_value]` (Average)
   - Title: "Avg Freight Cost by Region"
3. Create a **Measure** for freight percentage:
   - In the Data pane, right-click `fact_sales` and select **New measure**.
   - Paste: `Freight Pct = AVERAGEX(fact_sales, DIVIDE(fact_sales[freight_value], fact_sales[price]) * 100)`
4. Add a second **Clustered bar chart**:
   - Y-axis: `dim_region[region_name]`
   - X-axis: `[Freight Pct]`
   - Title: "Freight as % of Order Price"
5. Add **KPI cards** for:
   - Total freight value: `fact_sales[freight_value]` (Sum)
   - Avg freight value: `fact_sales[freight_value]` (Average)
6. Add a **Slicer** using `dim_region[region_name]`.

---

## Publishing

When the report is complete, click **File > Publish > Publish to Power BI**. Select a workspace.
Share the report URL with stakeholders.
