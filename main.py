from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.data_loading import load_data
from src.data_cleaning import clean_data
from src.database import create_database, verify_totals
from src.analysis import run_analysis
from src.visualization import create_charts
from src.machine_learning import run_models
from src.review_analysis import analyze_reviews


def print_section(title):
    print("\n" + "=" * 68)
    print(f" {title}")
    print("=" * 68)


def main():
    for folder in ["clean", "charts", "output", "database"]:
        (ROOT / folder).mkdir(exist_ok=True)

    print_section("COFFEE SHOP MANAGEMENT - TERMINAL PROJECT")
    print("Execution mode: Python terminal only (no web frontend)\n")

    print_section("1. DATA LOADING")
    data = load_data(ROOT / "Data")

    print_section("2. RAW DATA DATABASE")
    raw_db = ROOT / "database" / "coffeeshop_raw.db"
    create_database(data, raw_db)
    print(f"Raw database created: {raw_db.relative_to(ROOT)}")

    print_section("3. DATA CLEANING")
    cleaned, cleaning_log = clean_data(data, ROOT / "clean")
    print("Cleaning actions:")
    for item in cleaning_log:
        print(f"  - {item['dataset']}: {item['action']} ({item['rows_changed']} rows changed)")
    print("Cleaned CSV files saved in clean/.")

    # Export a privacy-safe customer copy. Original phone numbers remain untouched in Data/.
    safe_customers = cleaned["customers"].copy()
    if "phone" in safe_customers:
        safe_customers["phone"] = safe_customers["phone"].astype(str).str.replace(r"\D", "", regex=True).apply(
            lambda value: ("X" * max(0, len(value) - 4) + value[-4:]) if value else ""
        )
    safe_customers.to_csv(ROOT / "output" / "customers_masked.csv", index=False)

    print_section("4. CLEAN DATABASE AND VERIFICATION")
    clean_db = ROOT / "database" / "coffeeshop.db"
    create_database(cleaned, clean_db)
    print(f"Clean database created: {clean_db.relative_to(ROOT)}")
    totals = verify_totals(cleaned["sales"], clean_db)

    print_section("5. BUSINESS DATA ANALYSIS")
    summary, results = run_analysis(cleaned, clean_db, ROOT / "output")
    print(f"Total revenue             : Rs. {summary['total_revenue']:,.2f}")
    print(f"Total bills               : {summary['total_bills']:,}")
    print(f"Unique purchasing customers: {summary['unique_customers_in_sales']:,}")
    print(f"Units sold                : {summary['units_sold']:,}")
    print(f"Average bill value        : Rs. {summary['average_bill']:,.2f}")
    print(f"Top product               : {summary['top_product']}")
    print(f"Top category              : {summary['top_category']}")
    print(f"Busiest month             : {summary['busiest_month']}")
    print(f"Busiest weekday           : {summary['busiest_weekday']}")
    print(f"Products at/below reorder : {summary['low_stock_count']}")
    print(f"Review count              : {summary['review_count']}")
    avg_rating = summary.get("average_rating")
    if pd.isna(avg_rating):
        print("Average review rating     : N/A")
    else:
        print(f"Average review rating     : {float(avg_rating):.2f}/5")

    print_section("6. INVENTORY ALERTS")
    stock = results["stock"]
    if stock.empty:
        print("No products are currently at or below their reorder level.")
    else:
        for _, row in stock.iterrows():
            print(f"  {row.get('product_name', row.get('product_id'))}: stock={row['stock_qty']}, reorder level={row['reorder_level']}")

    print_section("7. CUSTOMER REVIEW ANALYSIS")
    sentiments = analyze_reviews(cleaned["reviews"], ROOT / "output")
    if sentiments.empty:
        print("No reviews available.")
    else:
        for label, count in sentiments.items():
            print(f"  {label}: {count}")
        print("Note: sentiment uses a simple keyword baseline, not a trained NLP model.")

    print_section("8. MACHINE LEARNING")
    ml_report = run_models(cleaned, ROOT / "output")
    for line in ml_report:
        print("  " + line)

    print_section("9. VISUALIZATION")
    create_charts(results, ROOT / "charts")
    print("Created four PNG charts in charts/:")
    for p in sorted((ROOT / "charts").glob("*.png")):
        print(f"  - {p.name}")

    # Save a compact, reproducible summary for the project report.
    pd.DataFrame([summary | totals]).to_csv(ROOT / "output" / "project_summary.csv", index=False)
    memo = [
        "COFFEE SHOP - OWNER SUMMARY",
        "",
        f"Verified cleaned revenue: Rs. {summary['total_revenue']:,.2f}",
        f"Busiest month in the supplied records: {summary['busiest_month']}",
        f"Top product by revenue: {summary['top_product']}",
        f"Products at or below reorder level: {summary['low_stock_count']}",
        "",
        "Suggested actions (confirm with the detailed output files):",
        "1. Review and reorder products listed in output/low_stock_products.csv.",
        "2. Use output/monthly_revenue.csv and charts/ to plan staffing and stock for busy periods.",
        "3. Review output/review_sentiment.csv to identify customer feedback themes.",
        "",
        "Data note: findings are calculated from the supplied CSV files after the documented cleaning rules.",
    ]
    (ROOT / "output" / "owner_summary.txt").write_text("\n".join(memo), encoding="utf-8")

    print_section("PROJECT EXECUTION COMPLETED")
    print("Generated folders: clean/, charts/, output/, database/")
    print("Open output/owner_summary.txt for a short business summary.")
    print("Original files in Data/ were not modified.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nPROJECT ERROR: {exc}")
        print("Check that all four CSV files are present in the Data folder and install requirements.txt.")
        raise
