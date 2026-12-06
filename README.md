# Python Sales Data Automation Toolkit

A small, configurable Python data pipeline that combines CSV/XLSX sales files, validates records, calculates sales metrics, and exports a formatted Excel workbook with charts.

## Features

- Batch-load `.csv` and `.xlsx` files from an input directory.
- Support UTF-8 CSV files with a GB18030 fallback.
- Normalize required fields and validate dates, quantities, and prices.
- Track rejected records with explicit rejection reasons.
- Reconcile input rows against retained and rejected rows.
- Calculate order, revenue, product, and monthly metrics.
- Generate a six-sheet Excel report with an executive dashboard, KPI cards, embedded charts, and text-category caches.
- Run from the command line with JSON configuration and CLI overrides.
- Automated tests for cleaning, analytics, and workbook output.

## Project structure

```text
python-data-automation/
├── config.json
├── data/                  # Input CSV/XLSX files
├── output/                # Generated reports
├── src/
│   ├── loader.py
│   ├── cleaner.py
│   ├── analyzer.py
│   └── reporter.py
├── tests/
│   └── test_pipeline.py
├── main.py
├── generate_sample.py
├── requirements.txt
└── README.md
```

## Quick start

Python 3.10+ is recommended.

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

The report is written to `output/sales_report.xlsx` by default.

## Command-line options

```bash
python main.py --input data --output output
python main.py --input ./incoming --output ./reports --filename monthly_sales.xlsx
python main.py --strict
python main.py --config config.json
```

`--strict` stops the run if any source file cannot be loaded. Without strict mode, unreadable files are logged and remaining valid files are processed.

## Configuration

Edit `config.json`:

```json
{
  "input_dir": "data",
  "output_dir": "output",
  "recursive_input": false,
  "strict_loading": false,
  "report_filename": "sales_report.xlsx"
}
```

The current CLI supports input/output directories, strict loading, and report filename overrides. Recursive loading is available through the `DataLoader` API.

## Input schema

Each source file must contain these columns:

| Column | Meaning | Validation |
|---|---|---|
| `order_id` | Unique order identifier | Required, non-empty |
| `date` | Order date | Must parse as a date |
| `product` | Product name | Required, non-empty |
| `quantity` | Units ordered | Numeric and greater than zero |
| `unit_price` | Price per unit | Numeric and zero or greater |

### Important deduplication assumption

This demo assumes **one row per order** and removes later rows with a repeated `order_id`, keeping the first valid row. If your source contains multiple product line items per order, do not use `order_id` as the deduplication key. Add a unique `line_item_id` and adapt the cleaner to deduplicate by that field instead.

## Workbook sheets

1. `Dashboard` – executive KPI cards, product and monthly charts, and data-quality summary.
2. `Product Sales` – revenue and units by product, with a column chart.
3. `Monthly Sales` – monthly revenue, units, and orders, with a trend chart.
4. `Cleaned Data` – retained validated records.
5. `Data Quality` – input, retained, and rejected row counts.
6. `Rejected Rows` – excluded records and their rejection reasons.

## Run tests

```bash
python -m pytest -v
```

## Limitations

- The example is an order-level sales report, not a full accounting system.
- Currency is not inferred; input prices must use one consistent currency.
- Tax, refunds, discounts, time zones, and multi-line orders require business-specific rules.
- Excel chart rendering can vary slightly between spreadsheet applications.

## Example data

`generate_sample.py` creates fictional order data for demonstration. No customer or company data is required.
