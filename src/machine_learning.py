from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score, confusion_matrix

def run_models(cleaned: dict[str, pd.DataFrame], output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    sales = cleaned["sales"].copy()
    sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
    sales = sales.dropna(subset=["sale_date"])
    report = []

    # Regression: estimate bill amount from basket information and calendar fields.
    bills = sales.groupby("bill_id").agg(
        bill_amount=("total_amount","sum"), total_quantity=("quantity","sum"),
        line_count=("sale_id","count"), average_unit_price=("unit_price","mean"),
        sale_date=("sale_date","min")
    ).reset_index()
    bills["month"] = bills["sale_date"].dt.month
    bills["weekday"] = bills["sale_date"].dt.dayofweek
    features = ["total_quantity", "line_count", "average_unit_price", "month", "weekday"]
    if len(bills) >= 8:
        X_train, X_test, y_train, y_test = train_test_split(bills[features], bills["bill_amount"], test_size=0.25, random_state=42)
        reg = LinearRegression().fit(X_train, y_train)
        pred = reg.predict(X_test)
        report.append(f"Linear Regression (bill amount): MAE Rs. {mean_absolute_error(y_test, pred):,.2f}; R2 {r2_score(y_test, pred):.3f}")
    else:
        report.append("Linear Regression skipped: not enough bill records for a train/test split.")

    # Classification: Cash versus Digital, using transaction and calendar features only.
    if "payment_mode" in sales:
        sales["payment_class"] = sales["payment_mode"].astype(str).str.lower().apply(lambda x: "Cash" if x == "cash" else "Digital")
        sales["month"] = sales["sale_date"].dt.month
        sales["weekday"] = sales["sale_date"].dt.dayofweek
        class_features = ["quantity", "unit_price", "month", "weekday"]
        if sales["payment_class"].nunique() == 2 and sales["payment_class"].value_counts().min() >= 2:
            X_train, X_test, y_train, y_test = train_test_split(sales[class_features], sales["payment_class"], test_size=0.25, random_state=42, stratify=sales["payment_class"])
            clf = DecisionTreeClassifier(max_depth=4, random_state=42).fit(X_train, y_train)
            pred = clf.predict(X_test)
            labels = sorted(sales["payment_class"].unique())
            cm = confusion_matrix(y_test, pred, labels=labels)
            pd.DataFrame(cm, index=[f"actual_{x}" for x in labels], columns=[f"predicted_{x}" for x in labels]).to_csv(output_dir / "payment_confusion_matrix.csv")
            report.append(f"Decision Tree (Cash/Digital): accuracy {accuracy_score(y_test, pred):.3f}; baseline {y_test.value_counts(normalize=True).max():.3f}; labels {labels}")
        else:
            report.append("Decision Tree skipped: target requires at least two classes with enough samples.")

    # K-Means: customer RFM-style groups based on visits and spending.
    customer = sales.groupby("customer_id").agg(visits=("bill_id","nunique"), total_spent=("total_amount","sum")).reset_index()
    if len(customer) >= 3:
        scaler = StandardScaler()
        scaled = scaler.fit_transform(customer[["visits", "total_spent"]])
        km = KMeans(n_clusters=3, random_state=42, n_init=10)
        customer["cluster"] = km.fit_predict(scaled)
        customer.to_csv(output_dir / "customer_segments.csv", index=False)
        cluster_summary = customer.groupby("cluster").agg(customers=("customer_id","count"), avg_visits=("visits","mean"), avg_spent=("total_spent","mean"))
        cluster_summary.to_csv(output_dir / "customer_cluster_summary.csv")
        report.append("K-Means (customer segmentation): created 3 groups using visit count and total spend. See customer_cluster_summary.csv.")
    else:
        report.append("K-Means skipped: fewer than three purchasing customers.")

    (output_dir / "machine_learning_report.txt").write_text("\n".join(report), encoding="utf-8")
    return report
