# CoffeeShop Management and Analytics

A terminal-only Python project built around the four CSV files supplied in the original ZIP. There is **no frontend**: run it from the VS Code terminal with `python main.py`.

## Features
- Load sales, customers, products and reviews CSV files.
- Preserve original files in `Data/` and write cleaned copies to `clean/`.
- Record cleaning actions in `clean/cleaning_log.csv`.
- Create raw and cleaned SQLite databases.
- Verify that Python, Pandas and SQL totals agree.
- Analyse revenue by category/product/month, bills by weekday, payment modes, customers and stock.
- Generate four Matplotlib PNG charts.
- Run Linear Regression (bill amount), Decision Tree (Cash/Digital) and K-Means (customer segmentation).
- Run a simple transparent keyword-based review sentiment baseline.
- Export masked customer phone numbers for safe sharing.
- Write CSV and TXT reports in `output/`.

## Requirements
- Python 3.10 or newer
- VS Code with the Python extension (recommended)

## Setup in VS Code
1. Extract the ZIP file.
2. Open the extracted `CoffeeShop` folder in VS Code.
3. Open **Terminal -> New Terminal**.
4. (Recommended) Create and activate a virtual environment:

   Windows PowerShell:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install packages:
   ```bash
   python -m pip install -r requirements.txt
   ```
6. Run the complete project:
   ```bash
   python main.py
   ```

## Project structure
```text
CoffeeShop/
├── Data/                  # Original supplied CSV files; do not edit
├── src/                   # Python modules
├── clean/                 # Generated cleaned CSVs and cleaning log
├── charts/                # Generated PNG charts
├── output/                # Analysis, model and owner reports
├── database/              # Raw and cleaned SQLite databases
├── reference/             # Original project brief and starter skeleton
├── main.py                # Main execution file
└── requirements.txt
```

## Important output files
- `output/project_summary.csv` — key project metrics.
- `output/owner_summary.txt` — short owner-facing summary.
- `output/low_stock_products.csv` — inventory reorder alerts.
- `output/customer_segments.csv` — K-Means customer groups.
- `output/machine_learning_report.txt` — model evaluation.
- `output/review_sentiment.csv` — review-level sentiment labels.
- `clean/cleaning_log.csv` — data cleaning audit trail.
- `charts/*.png` — four generated charts.
- `database/coffeeshop_raw.db` and `database/coffeeshop.db` — SQLite databases.

## Data and modelling notes
- The original four CSV files are preserved unchanged in `Data/`.
- Duplicate sales are identified by repeated `sale_id`; the first occurrence is retained. Invalid or missing quantities/prices and invalid dates are excluded. Payment labels are standardized. Transaction totals are recalculated as `quantity * unit_price`.
- Customer age gaps are filled with the median age where available.
- The three-way total check is performed on the cleaned sales dataset. It checks calculation consistency; it does not prove that the source records are factually correct.
- The bill amount regression, Cash/Digital classifier and customer segmentation are educational baseline models. Their metrics depend on the supplied data and split, and should not be presented as guaranteed business predictions.
- Review sentiment is a basic keyword baseline, not a trained NLP model.
- AI/GenAI is not connected to an external provider in this offline terminal version. Use the generated, masked summaries as input to an approved AI tool only if your course requires a GenAI demonstration. Never upload unmasked phone numbers or personal data.
- Results may differ from figures printed in the project brief because this program calculates from the actual CSV files included in the ZIP.











"git add .
git commit -m "Updated project"
git push"