"""Run the full pipeline:  python -m src.pipeline"""
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from src.clean import clean_sales
from src.generate_data import generate
from src.report import build_excel, build_markdown

ROOT = Path(__file__).resolve().parent.parent
IST = timezone(timedelta(hours=5, minutes=30))


def run_queries(sales, inventory):
    with closing(sqlite3.connect(":memory:")) as con:
        sales.to_sql("sales", con, index=False)
        inventory.to_sql("inventory", con, index=False)
        results = {p.stem: pd.read_sql_query(p.read_text(), con)
                   for p in sorted((ROOT / "sql").glob("*.sql"))}
    stores = results["store_performance"]
    previous = stores["revenue_prev_7d"].where(stores["revenue_prev_7d"] != 0)
    stores["growth_pct"] = ((stores["revenue_last_7d"] / previous - 1) * 100).round(1).fillna(0)
    return results


def make_kpis(results):
    stores = results["store_performance"]
    last, prev = stores["revenue_last_7d"].sum(), stores["revenue_prev_7d"].sum()
    growth = float((last / prev - 1) * 100) if prev else 0.0
    return [
        ("Revenue, last 7 days (INR)", float(last), "#,##0"),
        ("Week-on-week growth", growth, '0.0"%"'),
        ("Units sold, last 7 days", int(stores["units_last_7d"].sum()), "#,##0"),
        ("Best store", stores.iloc[0]["store_id"], "General"),
        ("Low stock alerts", len(results["low_stock"]), "0"),
    ]


def main():
    report_date = datetime.now(IST).date() - timedelta(days=1)
    raw_dir, processed, reports = ROOT / "data/raw", ROOT / "data/processed", ROOT / "reports"
    for folder in (raw_dir, processed, reports):
        folder.mkdir(parents=True, exist_ok=True)

    # 1. Extract (replace this step with your own data source)
    sales_raw, inventory = generate(report_date)
    sales_raw.to_csv(raw_dir / "sales.csv", index=False)
    inventory.to_csv(raw_dir / "inventory.csv", index=False)

    # 2. Clean
    sales, quality = clean_sales(pd.read_csv(raw_dir / "sales.csv"))
    sales.to_csv(processed / "sales_clean.csv", index=False)

    # 3. Analyse with SQL
    results = run_queries(sales, pd.read_csv(raw_dir / "inventory.csv"))
    kpis = make_kpis(results)

    # 4. Report
    build_excel(reports / "MIS_Report.xlsx", kpis, results, quality)
    build_markdown(reports / "summary.md", report_date, kpis, results)
    print(f"Done. Report date: {report_date}. Data quality: {quality}")


if __name__ == "__main__":
    main()
