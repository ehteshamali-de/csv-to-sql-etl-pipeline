# CSV-to-SQL Sales ETL Pipeline

An end-to-end **Data Engineering** pipeline that extracts raw sales order records from CSV, enforces data quality rules with quarantine handling, transforms and enriches valid rows, loads them into an SQLite warehouse (`fact_orders`), and runs SQL analytics using pure Python.

## Architecture & Data Flow

```text
raw_orders.csv ──▶ Extract ──▶ Validate & Transform ──▶ Load (SQLite: fact_orders) ──▶ SQL Analytics
                                      │
                                      ▼
                             rejected_orders.csv (Data Quality Quarantine)
```

1. **Extract (`src/etl_pipeline.py`):** Reads raw order rows from `data/raw_orders.csv` using schema-mapped dictionary parsing (`csv.DictReader`).
2. **Validate & Quarantine (`src/etl_pipeline.py`):** Enforces data quality rules (non-empty `customer_name`, valid numeric `quantity` and positive `unit_price`) and routes bad records to `output/rejected_orders.csv` with a `rejection_reason` column instead of silently dropping them or polluting the warehouse.
3. **Transform (`src/etl_pipeline.py`):** Trims whitespace, standardizes `category` casing, derives `total_amount` (`quantity * unit_price`), and stamps UTC/local `loaded_at` audit metadata.
4. **Load (`src/etl_pipeline.py`):** Creates a typed `fact_orders` table in SQLite (`output/sales_warehouse.db`) with `PRIMARY KEY` and `NOT NULL` constraints and loads clean records cleanly.
5. **Analyze (`sql/analytics_queries.sql`):** Runs `GROUP BY` aggregation queries to surface category revenue, daily sales trends, and top customers.

## Project Structure

```text
csv-to-sql-etl-pipeline/
├── data/
│   └── raw_orders.csv          # Sample raw input data with intentional anomalies
├── sql/
│   └── analytics_queries.sql   # Analytical SQL queries (GROUP BY & aggregations)
├── src/
│   └── etl_pipeline.py         # End-to-end ETL pipeline script
├── .gitignore                  # Excludes generated output/ warehouse & quarantine files
└── README.md                   # Project documentation
```

## Setup & Usage

```bash
# 1. Clone the repository
git clone [https://github.com/ehteshamali-de/csv-to-sql-etl-pipeline.git](https://github.com/ehteshamali-de/csv-to-sql-etl-pipeline.git)
cd csv-to-sql-etl-pipeline

# 2. Run the ETL pipeline (uses Python standard library only)
python src/etl_pipeline.py
```

## Sample Execution Output

```text
[EXTRACT] Read 7 raw rows from data/raw_orders.csv
[TRANSFORM] Valid rows: 5 | Rejected rows: 2
[QUALITY] Quarantined 2 rows to output/rejected_orders.csv
[LOAD] Loaded 5 rows into output/sales_warehouse.db (table: fact_orders)

--- Revenue by Category ---
Category: Electronics      | Orders: 2 | Units: 3 | Revenue: $799.99
Category: Books            | Orders: 2 | Units: 5 | Revenue: $91.5
Category: Home & Kitchen   | Orders: 1 | Units: 1 | Revenue: $85.0
```