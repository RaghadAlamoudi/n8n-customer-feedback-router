import pandas as pd
import os

RAW_PATH = "raw_data/duolingo_reviews_20250410_214632.csv"
OUTPUT_PATH = "../data/app_reviews2.csv"

# Manual category labels, keyed by the row's position in the stratified
# sample below (not the original dataset index). Assigned by reading each
# review's full text - see README for the reasoning behind each category.
CATEGORY_LABELS = {
    0: "Monetization/Paywall", 1: "Content/Curriculum Quality", 2: "Monetization/Paywall",
    3: "Monetization/Paywall", 4: "Bug/Technical", 5: "Monetization/Paywall",
    6: "Bug/Technical", 7: "Monetization/Paywall", 8: "Content/Curriculum Quality",
    9: "UX/Usability", 10: "Monetization/Paywall", 11: "Bug/Technical",
    12: "Positive/No Action", 13: "Monetization/Paywall", 14: "Positive/No Action",
    15: "Monetization/Paywall", 16: "Positive/No Action", 17: "Monetization/Paywall",
    18: "Monetization/Paywall", 19: "Bug/Technical", 20: "Positive/No Action",
    21: "Content/Curriculum Quality", 22: "Monetization/Paywall", 23: "Content/Curriculum Quality",
    24: "Bug/Technical", 25: "Monetization/Paywall", 26: "Positive/No Action",
    27: "Content/Curriculum Quality", 28: "UX/Usability", 29: "Bug/Technical",
    30: "Bug/Technical", 31: "Positive/No Action", 32: "Positive/No Action",
    33: "Monetization/Paywall", 34: "Monetization/Paywall", 35: "Monetization/Paywall",
    36: "Monetization/Paywall", 37: "UX/Usability", 38: "Monetization/Paywall",
    39: "Positive/No Action", 40: "Positive/No Action", 41: "Content/Curriculum Quality",
    42: "Bug/Technical", 43: "Content/Curriculum Quality", 44: "Bug/Technical",
    45: "Positive/No Action", 46: "Monetization/Paywall", 47: "Monetization/Paywall",
    48: "UX/Usability", 49: "Monetization/Paywall", 50: "Monetization/Paywall",
    51: "Content/Curriculum Quality", 52: "Bug/Technical", 53: "Monetization/Paywall",
    54: "Content/Curriculum Quality",
}


def build_sample(df: pd.DataFrame) -> pd.DataFrame:
    """Stratified sample: skews toward negative reviews (25 low, 15 mid,
    15 positive) to mirror real review volume, while keeping enough
    positive rows to test the 'no action needed' routing path."""
    low = df[df["score"] <= 2].sample(25, random_state=7)
    mid = df[df["score"] == 3].sample(15, random_state=7)
    high = df[df["score"] >= 4].sample(15, random_state=7)
    sample = pd.concat([low, mid, high]).sample(frac=1, random_state=7).reset_index(drop=True)
    return sample[["reviewId", "content", "score", "at"]]


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    df = pd.read_csv(RAW_PATH)
    sample = build_sample(df)
    sample["category"] = sample.index.map(CATEGORY_LABELS)
    sample = sample.rename(columns={"reviewId": "review_id", "at": "created_at"})

    sample.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote {len(sample)} rows to {OUTPUT_PATH}")
    print(sample["category"].value_counts())


if __name__ == "__main__":
    main()
