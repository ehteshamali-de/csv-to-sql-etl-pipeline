# CSV-to-SQL Sales ETL Pipeline

An end-to-end beginner **Data Engineering** project demonstrating ingestion, data quality validation, transformation, SQLite warehouse loading, and SQL analytics using pure Python.

## Architecture

```text
raw_orders.csv ──▶ Extract ──▶ Validate & Transform ──▶ Load (SQLite: fact_orders) ──▶ SQL Analytics
                                      │
                                      ▼
                             rejected_orders.csv (Data Quality Quarantine)