import sqlite3
from pathlib import Path
import pandas as pd

TABLES = ["sales", "customers", "products", "reviews"]

def create_database(data: dict[str, pd.DataFrame], db_path: Path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    with sqlite3.connect(db_path) as conn:
        for name in TABLES:
            data[name].to_sql(name, conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(sale_date)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(product_id)")
        conn.commit()

def sql_scalar(db_path: Path, query: str):
    with sqlite3.connect(db_path) as conn:
        return conn.execute(query).fetchone()[0]

def verify_totals(clean_sales: pd.DataFrame, db_path: Path):
    pandas_total = round(float(clean_sales["total_amount"].sum()), 2)
    with sqlite3.connect(db_path) as conn:
        sql_total = round(float(conn.execute("SELECT COALESCE(SUM(total_amount),0) FROM sales").fetchone()[0]), 2)
    python_total = round(sum(float(x) for x in clean_sales["total_amount"].tolist()), 2)
    print(f"  Python total : Rs. {python_total:,.2f}")
    print(f"  Pandas total : Rs. {pandas_total:,.2f}")
    print(f"  SQL total    : Rs. {sql_total:,.2f}")
    if not (python_total == pandas_total == sql_total):
        raise ValueError("Revenue verification failed: Python, Pandas and SQL totals do not match.")
    print("  Verification : PASSED (all three totals match)")
    return {"python_total":python_total, "pandas_total":pandas_total, "sql_total":sql_total}
