import csv
import os
import sqlite3
from datetime import datetime

RAW_FILE = "data/raw_orders.csv"
REJECTED_FILE = "output/rejected_orders.csv"
DB_FILE = "output/sales_warehouse.db"


def extract(file_path):
    """Step 1: Extract raw rows from CSV."""
    with open(file_path, mode="r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"[EXTRACT] Read {len(rows)} raw rows from {file_path}")
    return rows


def validate_and_transform(rows):
    """Step 2 & 3: Quarantine invalid rows and clean valid records."""
    clean_rows = []
    rejected_rows = []

    for row in rows:
        customer = (row.get("customer_name") or "").strip()
        category = (row.get("category") or "").strip().title()
        order_date = (row.get("order_date") or "").strip()

        # Data Quality Check 1: Missing customer name
        if not customer:
            row["rejection_reason"] = "Missing customer_name"
            rejected_rows.append(row)
            continue

        # Data Quality Check 2: Valid numeric quantity and positive price
        try:
            order_id = int(row["order_id"])
            quantity = int(row["quantity"])
            unit_price = float(row["unit_price"])
            if quantity <= 0 or unit_price <= 0:
                raise ValueError("Non-positive quantity or price")
        except (ValueError, TypeError):
            row["rejection_reason"] = "Invalid quantity or unit_price"
            rejected_rows.append(row)
            continue

        # Transformation: Compute total_amount and add load timestamp
        clean_rows.append({
            "order_id": order_id,
            "order_date": order_date,
            "customer_name": customer,
            "category": category,
            "quantity": quantity,
            "unit_price": round(unit_price, 2),
            "total_amount": round(quantity * unit_price, 2),
            "loaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })

    print(f"[TRANSFORM] Valid rows: {len(clean_rows)} | Rejected rows: {len(rejected_rows)}")
    return clean_rows, rejected_rows


def save_rejected(rejected_rows, file_path):
    """Save quarantined records for auditing."""
    if not rejected_rows:
        return
    fieldnames = list(rejected_rows[0].keys())
    with open(file_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rejected_rows)
    print(f"[QUALITY] Quarantined {len(rejected_rows)} rows to {file_path}")


def load_to_sqlite(clean_rows, db_path):
    """Step 4: Create warehouse table and load clean records."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS fact_orders;")
    cursor.execute("""
        CREATE TABLE fact_orders (
            order_id INTEGER PRIMARY KEY,
            order_date TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL,
            loaded_at TEXT NOT NULL
        );
    """)

    cursor.executemany("""
        INSERT INTO fact_orders (
            order_id, order_date, customer_name, category,
            quantity, unit_price, total_amount, loaded_at
        ) VALUES (
            :order_id, :order_date, :customer_name, :category,
            :quantity, :unit_price, :total_amount, :loaded_at
        );
    """, clean_rows)

    conn.commit()
    print(f"[LOAD] Loaded {len(clean_rows)} rows into {db_path} (table: fact_orders)")
    return conn


def run_analytics(conn):
    """Step 5: Run SQL summary query on loaded warehouse table."""
    cursor = conn.cursor()
    print("\n--- Revenue by Category ---")
    query = """
        SELECT
            category,
            COUNT(order_id) AS total_orders,
            SUM(quantity) AS units_sold,
            ROUND(SUM(total_amount), 2) AS total_revenue
        FROM fact_orders
        GROUP BY category
        ORDER BY total_revenue DESC;
    """
    for row in cursor.execute(query):
        print(f"Category: {row[0]:<16} | Orders: {row[1]} | Units: {row[2]} | Revenue: ${row[3]}")


def main():
    os.makedirs("output", exist_ok=True)
    raw_data = extract(RAW_FILE)
    clean_data, rejected_data = validate_and_transform(raw_data)
    save_rejected(rejected_data, REJECTED_FILE)
    conn = load_to_sqlite(clean_data, DB_FILE)
    run_analytics(conn)
    conn.close()


if __name__ == "__main__":
    main()