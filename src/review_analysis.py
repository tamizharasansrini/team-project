from pathlib import Path
import pandas as pd

POSITIVE = {"excellent", "good", "great", "friendly", "pleasant", "fresh", "delicious", "love", "amazing", "best", "quick"}
NEGATIVE = {"bad", "poor", "slow", "late", "stale", "cold", "rude", "expensive", "not", "worst", "dirty", "unfresh"}

def analyze_reviews(reviews: pd.DataFrame, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    df = reviews.copy()
    def classify(text):
        words = set(str(text).lower().replace(".", " ").replace(",", " ").split())
        score = len(words & POSITIVE) - len(words & NEGATIVE)
        return "Positive" if score > 0 else "Negative" if score < 0 else "Neutral"
    df["sentiment"] = df["review_text"].apply(classify)
    df.to_csv(output_dir / "review_sentiment.csv", index=False)
    counts = df["sentiment"].value_counts()
    counts.rename("review_count").to_csv(output_dir / "review_sentiment_summary.csv")
    return counts
