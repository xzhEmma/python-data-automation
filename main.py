"""Command-line entry point for the sales data automation toolkit."""
from __future__ import annotations
import argparse
import json
import logging
from pathlib import Path

from src.loader import DataLoader
from src.cleaner import DataCleaner
from src.analyzer import DataAnalyzer
from src.reporter import ExcelReporter


def load_config(path: str) -> dict:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with config_path.open("r", encoding="utf-8") as f:
        config = json.load(f)
    return config


def run(input_dir: str, output_dir: str, strict: bool = False, filename: str = "sales_report.xlsx", recursive: bool = False) -> Path:
    raw = DataLoader(input_dir, recursive=recursive).load_all(strict=strict)
    cleaner = DataCleaner(raw)
    cleaned = cleaner.clean()
    if cleaned.empty:
        raise ValueError("All input rows were rejected; no report was generated.")
    analyzer = DataAnalyzer(cleaned)
    reporter = ExcelReporter(output_dir, filename)
    report_path = reporter.generate(
        cleaned_df=cleaned,
        analyzer=analyzer,
        quality_report=cleaner.get_report(),
        rejected_df=cleaner.get_rejected(),
    )
    logging.info("Processed %d rows; retained %d; rejected %d", len(raw), len(cleaned), len(cleaner.get_rejected()))
    logging.info("Total revenue: %.2f", analyzer.get_summary()["total_revenue"])
    logging.info("Report saved to %s", report_path)
    return report_path


def main():
    parser = argparse.ArgumentParser(description="Clean, analyze and report sales CSV/XLSX files.")
    parser.add_argument("--config", default="config.json", help="Path to JSON configuration")
    parser.add_argument("--input", help="Override input directory")
    parser.add_argument("--output", help="Override output directory")
    parser.add_argument("--strict", action="store_true", help="Fail if any source file cannot be loaded")
    parser.add_argument("--filename", help="Output workbook filename")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    cfg = load_config(args.config)
    run(
        input_dir=args.input or cfg.get("input_dir", "data"),
        output_dir=args.output or cfg.get("output_dir", "output"),
        strict=args.strict or cfg.get("strict_loading", False),
        filename=args.filename or cfg.get("report_filename", "sales_report.xlsx"),
        recursive=cfg.get("recursive_input", False),
    )


if __name__ == "__main__":
    main()
