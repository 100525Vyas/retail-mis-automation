"""Data cleaning rules."""
import pandas as pd

KEYS = ["date", "store_id", "category"]


def clean_sales(df: pd.DataFrame):
    """Return (clean data, data quality log)."""
    total = len(df)
    df = df.dropna(subset=KEYS + ["units", "revenue"])
    missing = total - len(df)
    before = len(df)
    df = df.drop_duplicates(subset=KEYS, keep="first")
    duplicates = before - len(df)
    before = len(df)
    df = df[(df["units"] >= 0) & (df["revenue"] >= 0)]
    log = {
        "rows_received": total,
        "missing_removed": missing,
        "duplicates_removed": duplicates,
        "negative_removed": before - len(df),
        "rows_clean": len(df),
    }
    return df.reset_index(drop=True), log
