# Python Sales Data Automation Toolkit

## Project summary

A configurable Python pipeline that combines sales data from CSV and Excel files, validates and cleans records, calculates business metrics, and produces a formatted Excel workbook with an executive dashboard and charts.

## Problem

Small teams often receive sales data in multiple spreadsheets. Manually combining files, checking invalid records, calculating metrics, and preparing reports is repetitive and error-prone.

## Solution

This project automates the workflow from raw files to a shareable Excel report. It separates loading, validation, analysis, and reporting into independent modules so each stage can be tested and maintained.

## Key capabilities

- Batch ingestion of CSV and XLSX files.
- UTF-8 and GB18030 CSV decoding support.
- Required-field, date, quantity, and price validation.
- Rejected-row export with explicit rejection reasons.
- Row-count reconciliation between input, accepted, and rejected records.
- Product and monthly sales aggregation.
- Excel dashboard, KPI summary, charts, and detail sheets.
- JSON configuration and command-line overrides.
- Automated tests and GitHub Actions CI.

## Technology

Python, pandas, openpyxl, pytest, GitHub Actions.

## Demo result

The bundled fictional sample contains seven order rows across CSV and XLSX inputs. The pipeline retains seven valid rows, rejects zero rows, and calculates total revenue of 2,560 (currency is intentionally unspecified).

## Engineering notes and limitations

The demonstration assumes one row per order and deduplicates by `order_id`. Datasets containing multiple product line items per order should use a unique line-item key instead. The pipeline does not infer currency and does not implement taxes, refunds, discounts, or accounting rules.

## Links

- Source code: https://github.com/xzhEmma/python-data-automation
- Dashboard preview: `screenshots/dashboard_preview.png`
