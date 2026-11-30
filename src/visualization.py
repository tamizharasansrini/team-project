from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def create_charts(results: dict, charts_dir: Path):
    charts_dir.mkdir(parents=True, exist_ok=True)
    charts = [
        (results["category"], "bar", "Revenue by Product Category", "Category", "Revenue (Rs.)", "01_revenue_by_category.png"),
        (results["monthly"], "line", "Monthly Revenue", "Month", "Revenue (Rs.)", "02_monthly_revenue.png"),
        (results["weekday"], "bar", "Number of Bills by Weekday", "Day", "Number of Bills", "03_bills_by_weekday.png"),
        (results["payment"], "pie", "Payment Mode Share of Bills", "", "", "04_payment_mode.png"),
    ]
    for series, kind, title, xlabel, ylabel, filename in charts:
        fig, ax = plt.subplots(figsize=(9, 5))
        if kind == "bar":
            series.plot(kind="bar", ax=ax)
            ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
        elif kind == "line":
            series.plot(kind="line", marker="o", ax=ax)
            ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
            ax.tick_params(axis="x", rotation=45)
        else:
            if series.sum() > 0:
                series.plot(kind="pie", autopct="%1.1f%%", ax=ax, ylabel="")
            else:
                ax.text(0.5, 0.5, "No payment data", ha="center", va="center")
        ax.set_title(title)
        fig.tight_layout()
        fig.savefig(charts_dir / filename, dpi=150)
        plt.close(fig)
