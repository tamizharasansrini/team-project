from pathlib import Path
import sqlite3
import pandas as pd

def run_analysis(cleaned: dict[str, pd.DataFrame], db_path: Path, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    sales, products, customers, reviews = (cleaned[k].copy() for k in ["sales", "products", "customers", "reviews"])
    sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
    sales = sales.dropna(subset=["sale_date"])
    bills = sales.groupby("bill_id", dropna=False).agg(
        bill_amount=("total_amount", "sum"), quantity=("quantity", "sum"),
        line_count=("sale_id", "count"), sale_date=("sale_date", "min")
    ).reset_index()
    revenue = float(sales["total_amount"].sum())
    total_bills = int(sales["bill_id"].nunique())
    category = sales.merge(products[["product_id", "category", "product_name"]], on="product_id", how="left")
    by_category = category.groupby("category", dropna=False)["total_amount"].sum().sort_values(ascending=False)
    by_product = category.groupby("product_name", dropna=False).agg(revenue=("total_amount","sum"), units=("quantity","sum")).sort_values("revenue", ascending=False)
    monthly = sales.assign(month=sales["sale_date"].dt.to_period("M").astype(str)).groupby("month")["total_amount"].sum()
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday = sales.assign(day=sales["sale_date"].dt.day_name()).groupby("day")["bill_id"].nunique().reindex(weekday_order, fill_value=0)
    payment = sales.groupby("payment_mode")["bill_id"].nunique().sort_values(ascending=False)
    stock = products[products["stock_qty"] <= products["reorder_level"]].copy()
    customer_spend = sales.groupby("customer_id").agg(visits=("bill_id","nunique"), total_spent=("total_amount","sum")).sort_values("total_spent", ascending=False)
    customer_spend.to_csv(output_dir / "customer_spending.csv")
    by_category.rename("revenue").to_csv(output_dir / "revenue_by_category.csv")
    by_product.to_csv(output_dir / "product_performance.csv")
    monthly.rename("revenue").to_csv(output_dir / "monthly_revenue.csv")
    weekday.rename("bill_count").to_csv(output_dir / "bills_by_weekday.csv")
    payment.rename("bill_count").to_csv(output_dir / "payment_summary.csv")
    stock.to_csv(output_dir / "low_stock_products.csv", index=False)
    with sqlite3.connect(db_path) as conn:
        top5 = pd.read_sql_query("SELECT product_id, SUM(quantity) AS units_sold, SUM(total_amount) AS revenue FROM sales GROUP BY product_id ORDER BY revenue DESC LIMIT 5", conn)
    top5.to_csv(output_dir / "sql_top5_products.csv", index=False)
    summary = {
        "total_revenue": revenue, "total_bills": total_bills,
        "unique_customers_in_sales": int(sales["customer_id"].nunique()),
        "units_sold": int(sales["quantity"].sum()),
        "average_bill": float(bills["bill_amount"].mean()) if len(bills) else 0,
        "top_product": str(by_product.index[0]) if len(by_product) else "N/A",
        "top_category": str(by_category.index[0]) if len(by_category) else "N/A",
        "busiest_month": str(monthly.idxmax()) if len(monthly) else "N/A",
        "busiest_weekday": str(weekday.idxmax()) if len(weekday) else "N/A",
        "low_stock_count": int(len(stock)),
        "review_count": int(len(reviews)),
        "average_rating": float(reviews["rating"].mean()) if "rating" in reviews and reviews["rating"].notna().any() else 0,
    }
    return summary, {"category":by_category, "product":by_product, "monthly":monthly, "weekday":weekday, "payment":payment, "stock":stock, "customer_spend":customer_spend, "bills":bills}
