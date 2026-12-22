"""Build the Excel MIS report and the Markdown summary."""
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")


def _sheet(wb, title, df, formats=None):
    ws = wb.create_sheet(title)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False):
        ws.append(list(row))
    for cell in ws[1]:
        cell.fill, cell.font = HEADER_FILL, HEADER_FONT
        cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions[cell.column_letter].width = 20
    for index, name in enumerate(df.columns, start=1):
        if formats and name in formats:
            for r in range(2, ws.max_row + 1):
                ws.cell(r, index).number_format = formats[name]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def _chart(ws, chart, title, value_col, anchor):
    chart.title = title
    chart.add_data(Reference(ws, min_col=value_col, min_row=1, max_row=ws.max_row),
                   titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=ws.max_row))
    chart.legend = None
    for series in chart.series:
        series.smooth = False
    chart.width, chart.height = 22, 9
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    ws.add_chart(chart, anchor)


def build_excel(path, kpis, results, quality):
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(["Retail MIS Report (sample data)"])
    ws["A1"].font = Font(bold=True, size=16)
    ws.append([])
    for label, value, fmt in kpis:
        ws.append([label, value])
        ws.cell(ws.max_row, 2).number_format = fmt
        ws.cell(ws.max_row, 2).alignment = Alignment(horizontal="right")
    ws.append([])
    ws.append(["Data quality check"])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    for key, value in quality.items():
        ws.append([key.replace("_", " ").title(), value])
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 22

    money = "#,##0"
    stores = _sheet(wb, "Store Performance", results["store_performance"],
                    {"revenue_last_7d": money, "revenue_prev_7d": money,
                     "units_last_7d": money, "growth_pct": '0.0"%"'})
    _chart(stores, BarChart(), "Revenue by store, last 7 days", 2, "G2")
    cats = _sheet(wb, "Category Performance", results["category_performance"],
                  {"revenue_30d": money, "units_30d": money})
    _chart(cats, BarChart(), "Revenue by category, last 30 days", 2, "E2")
    trend = _sheet(wb, "Daily Trend", results["daily_trend"],
                   {"revenue": money, "units": money})
    _chart(trend, LineChart(), "Daily revenue, last 30 days", 2, "E2")
    _sheet(wb, "Low Stock Alerts", results["low_stock"])
    wb.save(path)


def build_markdown(path, report_date, kpis, results):
    lines = [f"# Daily MIS Summary: {report_date}", "",
             "_Sample (synthetic) data._", "", "| KPI | Value |", "|---|---|"]
    for label, value, fmt in kpis:
        if isinstance(value, float) and "%" in fmt:
            value = f"{value:+.1f}%"
        elif isinstance(value, (int, float)):
            value = f"{value:,.0f}"
        lines.append(f"| {label} | {value} |")
    lines += ["", "## Top 5 stores (last 7 days)", "",
              "| Store | Revenue (INR) | Growth |", "|---|---|---|"]
    for row in results["store_performance"].head(5).itertuples():
        lines.append(f"| {row.store_id} | {row.revenue_last_7d:,.0f} | {row.growth_pct:+.1f}% |")
    lines += ["", "## Most urgent low stock", "",
              "| Store | Category | Days of cover |", "|---|---|---|"]
    for row in results["low_stock"].head(5).itertuples():
        lines.append(f"| {row.store_id} | {row.category} | {row.days_of_cover} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
