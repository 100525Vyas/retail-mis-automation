from datetime import date

import pandas as pd

from src.clean import clean_sales
from src.generate_data import generate
from src.pipeline import make_kpis, run_queries


def test_cleaning_removes_bad_rows():
    row = {"date": "2026-01-01", "store_id": "ST01", "category": "Home",
           "units": 2, "revenue": 100.0}
    bad = pd.DataFrame([row, row, {**row, "store_id": None},
                        {**row, "store_id": "ST02", "units": -1}])
    clean, log = clean_sales(bad)
    assert len(clean) == 1
    assert (log["duplicates_removed"], log["missing_removed"], log["negative_removed"]) == (1, 1, 1)


def test_sql_totals_match_pandas():
    sales_raw, inventory = generate(date(2026, 1, 31))
    sales, _ = clean_sales(sales_raw)
    results = run_queries(sales, inventory)
    expected = sales[sales["date"] > "2026-01-24"]["revenue"].sum()
    assert abs(make_kpis(results)[0][1] - expected) < 15  # per-store rounding
    assert len(results["store_performance"]) == 15
    assert (results["low_stock"]["days_of_cover"] <= 7).all()


def test_same_date_gives_same_data():
    first, _ = generate(date(2026, 1, 31), days=5)
    second, _ = generate(date(2026, 1, 31), days=5)
    pd.testing.assert_frame_equal(first, second)
