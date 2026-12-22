"""Create SAMPLE retail data (synthetic, not from any real company).

The same date always produces the same numbers, so history stays stable
between daily runs. A few duplicate and blank rows are added on purpose so
the cleaning step has real work to do.
"""
import random
from datetime import date, timedelta

import pandas as pd

STORES = [f"ST{n:02d}" for n in range(1, 16)]
# category: (unit price, average units sold per store per day)
CATEGORIES = {
    "Apparel": (899, 14),
    "Footwear": (1499, 8),
    "Accessories": (399, 18),
    "Home": (649, 10),
}


def generate(end_date: date, days: int = 90):
    sales, inventory = [], []
    for offset in range(days - 1, -1, -1):
        day = end_date - timedelta(days=offset)
        rng = random.Random(day.toordinal())
        weekend = 1.35 if day.weekday() >= 5 else 1.0
        for store_no, store in enumerate(STORES):
            strength = 0.7 + (store_no % 5) * 0.15
            for category, (price, avg_units) in CATEGORIES.items():
                units = max(0, round(rng.gauss(avg_units * strength * weekend, 3)))
                sales.append({
                    "date": day.isoformat(),
                    "store_id": store,
                    "category": category,
                    "units": units,
                    "revenue": round(units * price * rng.uniform(0.9, 1.0), 2),
                })
        # deliberate data quality problems
        sales.append(dict(sales[-1]))
        sales.append({"date": day.isoformat(), "store_id": None,
                      "category": "Home", "units": 1, "revenue": 649})

    rng = random.Random(end_date.toordinal() + 1)
    for store in STORES:
        for category, (_, avg_units) in CATEGORIES.items():
            inventory.append({
                "store_id": store,
                "category": category,
                "stock_units": rng.randint(avg_units * 2, avg_units * 25),
            })
    return pd.DataFrame(sales), pd.DataFrame(inventory)
