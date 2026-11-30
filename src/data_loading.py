from pathlib import Path
import pandas as pd

FILES = {
    "sales": "sales.csv",
    "customers": "customers.csv",
    "products": "products.csv",
    "reviews": "reviews.csv",
}

def load_data(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load the four supplied CSV datasets without modifying the originals."""
    data = {}
    for name, filename in FILES.items():
        path = data_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Required dataset not found: {path}")
        dtype = {"phone": "string"} if name == "customers" else None
        data[name] = pd.read_csv(path, dtype=dtype)
        print(f"  Loaded {filename}: {len(data[name]):,} rows, {len(data[name].columns)} columns")
    return data
