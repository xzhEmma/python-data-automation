import zipfile
import pandas as pd
import pytest
from openpyxl import load_workbook

from src.cleaner import DataCleaner
from src.analyzer import DataAnalyzer
from src.reporter import ExcelReporter


@pytest.fixture

def sample_orders():
    return pd.DataFrame({
        "order_id": ["A1", "A2", "A3", "A4", "A4", None, "A7"],
        "date": ["2026-01-01", "2026-01-02", "bad-date", "2026-02-01", "2026-02-01", "2026-02-02", "2026-02-03"],
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Monitor", "Mouse", "  "],
        "quantity": [1, 2, 1, 1, 1, 2, 1],
        "unit_price": [100, 10, 20, 50, 50, 10, 5],
    })


def test_cleaner_reconciles_rows_and_rejects_bad_data(sample_orders):
    cleaner = DataCleaner(sample_orders)
    cleaned = cleaner.clean()
    report = cleaner.get_report()
    assert len(cleaned) == 3
    assert report["original_rows"] == report["final_rows"] + report["rejected_rows"]
    assert report["missing_rows_removed"] == 2
    assert report["invalid_rows_removed"] == 1
    assert report["duplicate_orders_removed"] == 1
    assert set(cleaner.get_rejected()["rejection_reason"]) == {
        "missing_required_value", "invalid_date_or_numeric_value", "duplicate_order_id"
    }


def test_cleaner_rejects_missing_schema():
    with pytest.raises(ValueError, match="Missing required columns"):
        DataCleaner(pd.DataFrame({"order_id": [1]})).clean()


def test_cleaner_does_not_mutate_input(sample_orders):
    original = sample_orders.copy(deep=True)
    DataCleaner(sample_orders).clean()
    pd.testing.assert_frame_equal(sample_orders, original)


def test_analyzer_metrics():
    df = pd.DataFrame({
        "order_id": ["1", "2"], "date": pd.to_datetime(["2026-01-01", "2026-02-01"]),
        "product": ["A", "B"], "quantity": [2, 1], "revenue": [20.0, 30.0]
    })
    analyzer = DataAnalyzer(df)
    assert analyzer.get_summary() == {
        "total_orders": 2, "total_revenue": 50.0,
        "total_units": 3.0, "average_order_value": 25.0
    }
    assert analyzer.sales_by_month()["month"].tolist() == ["2026-01", "2026-02"]


def test_analyzer_empty_data():
    df = pd.DataFrame(columns=["order_id", "date", "product", "quantity", "revenue"])
    assert DataAnalyzer(df).get_summary()["average_order_value"] == 0.0


def test_excel_report_contains_sheets_and_text_category_cache(tmp_path):
    df = pd.DataFrame({
        "order_id": ["1", "2"], "date": pd.to_datetime(["2026-01-01", "2026-02-01"]),
        "product": ["Laptop", "Mouse"], "quantity": [1, 2],
        "unit_price": [100.0, 10.0], "revenue": [100.0, 20.0]
    })
    analyzer = DataAnalyzer(df)
    output = ExcelReporter(tmp_path).generate(
        df, analyzer, {"original_rows": 2, "final_rows": 2}, pd.DataFrame()
    )
    wb = load_workbook(output)
    assert wb.sheetnames == ["Dashboard", "Product Sales", "Monthly Sales", "Cleaned Data", "Data Quality", "Rejected Rows"]
    assert len(wb["Product Sales"]._charts) == 1
    assert len(wb["Dashboard"]._charts) == 2
    assert wb["Dashboard"]["A1"].value == "SALES PERFORMANCE DASHBOARD"
    assert wb["Dashboard"]["A5"].value == 120.0
    with zipfile.ZipFile(output) as archive:
        xml = archive.read("xl/charts/chart1.xml").decode("utf-8")
        assert "strRef" in xml
        assert "Laptop" in xml and "Mouse" in xml


def test_reporter_writes_rejected_rows(tmp_path):
    df = pd.DataFrame({
        "order_id": ["1"], "date": pd.to_datetime(["2026-01-01"]),
        "product": ["A"], "quantity": [1], "unit_price": [5], "revenue": [5]
    })
    rejected = pd.DataFrame({"order_id": ["bad"], "rejection_reason": ["invalid"]})
    output = ExcelReporter(tmp_path).generate(df, DataAnalyzer(df), {"rejected_rows": 1}, rejected)
    wb = load_workbook(output)
    assert wb["Rejected Rows"]["A2"].value == "bad"


def test_loader_reads_csv_and_xlsx(tmp_path):
    from src.loader import DataLoader
    csv_path = tmp_path / "a.csv"
    xlsx_path = tmp_path / "b.xlsx"
    frame = pd.DataFrame({"order_id": ["1"], "product": ["测试"]})
    frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
    frame.to_excel(xlsx_path, index=False)
    loaded = DataLoader(tmp_path).load_all()
    assert len(loaded) == 2
    assert set(loaded["source_file"]) == {"a.csv", "b.xlsx"}


def test_loader_missing_directory(tmp_path):
    from src.loader import DataLoader
    with pytest.raises(FileNotFoundError):
        DataLoader(tmp_path / "missing").load_all()
