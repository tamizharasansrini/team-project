from pathlib import Path
import pandas as pd

PAYMENT_MAP = {
    "upi": "UPI", "google pay": "UPI", "gpay": "UPI", "phonepe": "UPI",
    "cash": "Cash", "card": "Card", "debit card": "Card", "credit card": "Card"
}

def clean_data(data: dict[str, pd.DataFrame], clean_dir: Path):
    clean_dir.mkdir(parents=True, exist_ok=True)
    log = []
    cleaned = {k: v.copy() for k, v in data.items()}

    sales = cleaned["sales"]
    before = len(sales)
    if "sale_id" in sales:
        sales = sales.drop_duplicates(subset=["sale_id"], keep="first").copy()
    log.append({"dataset":"sales", "action":"Remove repeated sale_id rows", "rows_before":before, "rows_after":len(sales), "rows_changed":before-len(sales)})

    before = len(sales)
    sales["quantity"] = pd.to_numeric(sales["quantity"], errors="coerce")
    sales["unit_price"] = pd.to_numeric(sales["unit_price"], errors="coerce")
    sales = sales.dropna(subset=["quantity", "unit_price"]).copy()
    sales = sales[(sales["quantity"] > 0) & (sales["unit_price"] >= 0)].copy()
    log.append({"dataset":"sales", "action":"Remove missing or invalid quantity/price rows", "rows_before":before, "rows_after":len(sales), "rows_changed":before-len(sales)})

    before = len(sales)
    if "payment_mode" in sales:
        normalized = sales["payment_mode"].astype("string").str.strip().str.lower()
        mapped = normalized.map(PAYMENT_MAP)
        # Keep unknown non-empty payment labels in a consistent title-case form rather than discarding data.
        sales["payment_mode"] = mapped.fillna(normalized.str.title())
        sales.loc[normalized.isna() | normalized.eq(""), "payment_mode"] = "Unknown"
    log.append({"dataset":"sales", "action":"Normalize payment mode labels", "rows_before":before, "rows_after":len(sales), "rows_changed":int((data['sales'].get('payment_mode', pd.Series(dtype=str)).astype(str).str.strip() != sales['payment_mode'].astype(str)).sum()) if len(data['sales']) == len(sales) else 0})

    old_amount = pd.to_numeric(sales.get("total_amount"), errors="coerce")
    recalculated_amount = sales["quantity"] * sales["unit_price"]
    changed_amounts = int(((old_amount - recalculated_amount).abs() > 0.01).sum()) if old_amount is not None else 0
    sales["total_amount"] = recalculated_amount
    log.append({"dataset":"sales", "action":"Recalculate total_amount as quantity multiplied by unit_price", "rows_before":len(sales), "rows_after":len(sales), "rows_changed":changed_amounts})
    if "sale_date" in sales:
        sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
        sales = sales.dropna(subset=["sale_date"])
    cleaned["sales"] = sales.copy()

    customers = cleaned["customers"]
    if "age" in customers:
        customers["age"] = pd.to_numeric(customers["age"], errors="coerce")
        if customers["age"].notna().any():
            customers["age"] = customers["age"].fillna(customers["age"].median())
    if "name" in customers:
        customers["name"] = customers["name"].astype("string").str.strip()
    if "area" in customers:
        customers["area"] = customers["area"].astype("string").str.strip()
    cleaned["customers"] = customers

    products = cleaned["products"]
    for col in ["cost_price", "selling_price", "stock_qty", "reorder_level"]:
        if col in products:
            products[col] = pd.to_numeric(products[col], errors="coerce")
    cleaned["products"] = products

    reviews = cleaned["reviews"]
    if "rating" in reviews:
        reviews["rating"] = pd.to_numeric(reviews["rating"], errors="coerce")
    if "review_text" in reviews:
        reviews["review_text"] = reviews["review_text"].fillna("").astype(str).str.strip()
    cleaned["reviews"] = reviews

    for name, df in cleaned.items():
        df.to_csv(clean_dir / f"clean_{name}.csv", index=False)
    pd.DataFrame(log).to_csv(clean_dir / "cleaning_log.csv", index=False)
    return cleaned, log
