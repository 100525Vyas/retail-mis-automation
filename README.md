# Retail MIS Report Automation

A daily retail MIS report that builds itself every morning at 9:00 AM IST using GitHub Actions.

> All data here is **synthetic sample data**. It does not come from any company.

## What it does

```mermaid
flowchart LR
    A[Sample sales and stock data] --> B[Clean with pandas]
    B --> C[KPIs with SQL]
    C --> D[Excel report with charts]
    C --> E[Summary page]
    D --> F[GitHub Actions saves it daily]
    E --> F
```

## Outputs

- [Today's summary](reports/summary.md)
- [Excel report](reports/MIS_Report.xlsx): KPIs, store and category performance, 30-day trend, low stock alerts
- [Clean data](data/processed/sales_clean.csv), ready for Power BI or Looker Studio

## Tools

Python, pandas, SQL (SQLite), openpyxl, pytest, GitHub Actions

## Run it yourself

```bash
pip install -r requirements.txt
python -m pytest -q
python -m src.pipeline
```

## Project layout

| Folder | Purpose |
|---|---|
| `src/` | Data generation, cleaning, report building |
| `sql/` | One file per KPI query |
| `tests/` | Checks that cleaning and totals are correct |
| `.github/workflows/` | Daily schedule |
