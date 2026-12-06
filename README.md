# Python Sales Data Automation Toolkit

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Tests](https://github.com/xzhEmma/python-data-automation/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-blue)

A configurable Python pipeline that combines sales data from CSV/XLSX files, validates records, calculates sales metrics, and exports a formatted Excel workbook with an executive dashboard and charts.

![Dashboard preview](screenshots/dashboard_preview.png)

## Features

- Batch-load `.csv` and `.xlsx` files.
- Support UTF-8 CSV files with a GB18030 fallback.
- Validate required fields, dates, quantities, and prices.
- Export rejected rows with explicit rejection reasons.
- Reconcile input, accepted, and rejected row counts.
- Calculate order, revenue, product, and monthly metrics.
- Generate a six-sheet Excel report with KPI dashboard and charts.
- Configure paths and report settings through JSON and CLI options.
- Run automated tests locally and through GitHub Actions.

## Quick start

Python 3.10 or later is recommended.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python generate_sample.py
python main.py
```

The report is generated at `output/sales_report.xlsx` by default.

## Command-line usage

```bash
python main.py --input data --output output
python main.py --input ./incoming --output ./reports --filename monthly_sales.xlsx
python main.py --strict
python main.py --config config.json
```

`--strict` stops processing if any input file cannot be loaded. Otherwise, unreadable files are logged and valid files continue through the pipeline.

## Input schema

| Field | Description | Validation |
|---|---|---|
| `order_id` | Order identifier | Required and non-empty |
| `date` | Order date | Must parse as a date |
| `product` | Product name | Required and non-empty |
| `quantity` | Units ordered | Numeric and greater than zero |
| `unit_price` | Unit price | Numeric and zero or greater |

### Deduplication assumption

This demo assumes one row per order and keeps the first valid row for each `order_id`. For order data with multiple product line items per order, use a unique line-item identifier and adapt the deduplication key accordingly.

## Workbook contents

1. `Dashboard` — KPIs, product and monthly charts, and data-quality summary.
2. `Product Sales` — revenue and units by product.
3. `Monthly Sales` — monthly revenue, units, and order counts.
4. `Cleaned Data` — validated records retained for analysis.
5. `Data Quality` — input, retained, and rejected row counts.
6. `Rejected Rows` — excluded records and rejection reasons.

## Tests

```bash
python -m pytest -v
```

GitHub Actions runs the test suite on Python 3.10, 3.11, and 3.12 for pushes and pull requests to `main`.

## Example data

`generate_sample.py` creates fictional order data. The bundled sample data contains no customer or company information. The demo calculates total revenue of 2,560 across seven valid order rows; currency is not inferred.

## Limitations

- This is a sales-reporting demo, not an accounting system.
- Input prices should use one consistent currency.
- Taxes, refunds, discounts, time zones, and multi-line orders require business-specific rules.
- Excel chart rendering may vary slightly across spreadsheet applications.

## Project case study and demo

See [`docs/project_demo_script.md`](docs/project_demo_script.md) for a short screen-recording plan. See [`docs/portfolio_case_study.md`](docs/portfolio_case_study.md) for the problem, solution, capabilities, technology, demo results, and engineering assumptions.
