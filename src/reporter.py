"""Create a formatted multi-sheet Excel sales report."""
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.data_source import AxDataSource, StrRef, StrData, StrVal
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.cell import coordinate_from_string


class ExcelReporter:
    def __init__(self, output_dir="output", filename="sales_report.xlsx"):
        self.output_dir = Path(output_dir)
        self.filename = filename
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, cleaned_df, analyzer, quality_report, rejected_df=None):
        output_path = self.output_dir / self.filename
        summary = analyzer.get_summary()
        products = analyzer.sales_by_product()
        monthly = analyzer.sales_by_month()
        summary_df = pd.DataFrame([{"Metric": k, "Value": v} for k, v in summary.items()])
        quality_df = pd.DataFrame([{"Metric": k, "Value": v} for k, v in quality_report.items()])
        rejected_df = rejected_df if rejected_df is not None else pd.DataFrame()

        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            summary_df.to_excel(writer, sheet_name="Dashboard", index=False)
            products.to_excel(writer, sheet_name="Product Sales", index=False)
            monthly.to_excel(writer, sheet_name="Monthly Sales", index=False)
            cleaned_df.to_excel(writer, sheet_name="Cleaned Data", index=False)
            quality_df.to_excel(writer, sheet_name="Data Quality", index=False)
            rejected_df.to_excel(writer, sheet_name="Rejected Rows", index=False)

        wb = load_workbook(output_path)
        for ws in wb.worksheets:
            self._format_sheet(ws)
        self._format_dashboard(wb["Dashboard"], wb, summary, quality_report)
        self._add_product_chart(wb["Product Sales"])
        self._add_monthly_chart(wb["Monthly Sales"])
        self._format_numbers(wb)
        wb.save(output_path)
        return output_path

    @staticmethod
    def _format_sheet(ws):
        ws.freeze_panes = "A2"
        if ws.max_row and ws.max_column:
            ws.auto_filter.ref = ws.dimensions
        navy = PatternFill("solid", fgColor="17365D")
        stripe = PatternFill("solid", fgColor="EEF3F8")
        for cell in ws[1]:
            cell.fill = navy
            cell.font = Font(bold=True, color="FFFFFF", size=10)
            cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 22
        for col in ws.columns:
            letter = get_column_letter(col[0].column)
            width = max((len(str(c.value)) if c.value is not None else 0) for c in col)
            ws.column_dimensions[letter].width = min(max(width + 3, 13), 38)
        for row in range(2, ws.max_row + 1):
            if row % 2 == 0:
                for cell in ws[row]:
                    cell.fill = stripe

    @staticmethod
    def _format_dashboard(ws, wb, summary, quality_report):
        """Build an executive-style dashboard with KPI cards and embedded charts."""
        # Clear the small source table written by pandas.
        for row in ws.iter_rows():
            for cell in row:
                cell.value = None
        ws._charts = []
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = "A4"
        ws.auto_filter.ref = None
        for col in range(1, 17):
            ws.column_dimensions[get_column_letter(col)].width = 13

        navy = "17365D"
        blue = "2F75B5"
        pale = "EAF1F8"
        white = "FFFFFF"
        muted = "64748B"
        green = "548235"
        thin_white = Side(style="thin", color=white)

        ws.merge_cells("A1:P1")
        title = ws["A1"]
        title.value = "SALES PERFORMANCE DASHBOARD"
        title.font = Font(name="Aptos Display", size=20, bold=True, color=white)
        title.fill = PatternFill("solid", fgColor=navy)
        title.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[1].height = 38
        for row in ws["A1:P1"]:
            for cell in row:
                cell.fill = PatternFill("solid", fgColor=navy)

        ws.merge_cells("A2:P2")
        ws["A2"] = "Executive summary | Generated automatically from validated sales data"
        ws["A2"].font = Font(size=10, italic=True, color=muted)
        ws["A2"].alignment = Alignment(vertical="center")
        ws.row_dimensions[2].height = 23

        cards = [
            ("A4:D4", "A5:D7", "TOTAL REVENUE", summary.get("total_revenue", 0), blue, "#,##0.00"),
            ("E4:H4", "E5:H7", "TOTAL ORDERS", summary.get("total_orders", 0), green, "#,##0"),
            ("I4:L4", "I5:L7", "UNITS SOLD", summary.get("total_units", 0), blue, "#,##0"),
            ("M4:P4", "M5:P7", "AVERAGE ORDER VALUE", summary.get("average_order_value", 0), green, "#,##0.00"),
        ]
        for label_range, value_range, label, value, color, number_format in cards:
            ws.merge_cells(label_range)
            ws.merge_cells(value_range)
            label_cell = ws[label_range.split(":")[0]]
            value_cell = ws[value_range.split(":")[0]]
            label_cell.value = label
            label_cell.font = Font(size=9, bold=True, color=white)
            label_cell.fill = PatternFill("solid", fgColor=color)
            label_cell.alignment = Alignment(horizontal="center", vertical="center")
            value_cell.value = value
            value_cell.number_format = number_format
            value_cell.font = Font(name="Aptos Display", size=21, bold=True, color=navy)
            value_cell.fill = PatternFill("solid", fgColor=pale)
            value_cell.alignment = Alignment(horizontal="center", vertical="center")
            for rng in (label_range, value_range):
                for row in ws[rng]:
                    for cell in row:
                        cell.border = Border(left=thin_white, right=thin_white, top=thin_white, bottom=thin_white)
                        if rng == label_range:
                            cell.fill = PatternFill("solid", fgColor=color)
                        else:
                            cell.fill = PatternFill("solid", fgColor=pale)
        for r in range(5, 8):
            ws.row_dimensions[r].height = 23

        # Use worksheet headings instead of chart titles to avoid overlapping plot areas.
        for span, heading in (("A9:H9", "REVENUE BY PRODUCT"),
                              ("I9:P9", "MONTHLY REVENUE TREND")):
            ws.merge_cells(span)
            cell = ws[span.split(":")[0]]
            cell.value = heading
            cell.font = Font(name="Aptos", size=11, bold=True, color=navy)
            cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[9].height = 24

        # Product chart on dashboard, sourced from the Product Sales worksheet.
        product_ws = wb["Product Sales"]
        if product_ws.max_row >= 2:
            product_chart = BarChart()
            product_chart.type = "bar"
            product_chart.style = 10
            product_chart.title = None
            product_chart.x_axis.title = "Revenue"
            product_chart.y_axis.title = "Product"
            product_chart.height = 7.5
            product_chart.width = 15
            product_chart.legend = None
            product_chart.add_data(Reference(product_ws, min_col=3, min_row=1, max_row=product_ws.max_row), titles_from_data=True)
            ExcelReporter._text_categories(product_chart, product_ws, 1)
            product_chart.varyColors = False
            ExcelReporter._configure_product_chart(product_chart)
            ws.add_chart(product_chart, "A10")

        # Monthly trend chart on dashboard, sourced from the Monthly Sales worksheet.
        monthly_ws = wb["Monthly Sales"]
        if monthly_ws.max_row >= 2:
            monthly_chart = LineChart()
            monthly_chart.style = 13
            monthly_chart.title = None
            monthly_chart.y_axis.title = "Revenue"
            monthly_chart.x_axis.title = "Month"
            monthly_chart.height = 7.5
            monthly_chart.width = 15
            monthly_chart.legend = None
            monthly_chart.add_data(Reference(monthly_ws, min_col=2, min_row=1, max_row=monthly_ws.max_row), titles_from_data=True)
            ExcelReporter._text_categories(monthly_chart, monthly_ws, 1)
            ExcelReporter._configure_monthly_chart(monthly_chart)
            ws.add_chart(monthly_chart, "I10")

        # Compact data-quality footer.
        footer_row = 27
        ws.merge_cells(start_row=footer_row, start_column=1, end_row=footer_row, end_column=16)
        footer = ws.cell(footer_row, 1)
        footer.value = "DATA QUALITY"
        footer.font = Font(bold=True, color=white, size=11)
        footer.fill = PatternFill("solid", fgColor=navy)
        footer.alignment = Alignment(vertical="center")
        for col in range(1, 17):
            ws.cell(footer_row, col).fill = PatternFill("solid", fgColor=navy)
        quality_items = [
            ("Input rows", quality_report.get("original_rows", 0)),
            ("Retained rows", quality_report.get("final_rows", 0)),
            ("Rejected rows", quality_report.get("rejected_rows", 0)),
        ]
        for idx, (label, value) in enumerate(quality_items):
            start_col = 1 + idx * 5
            ws.merge_cells(start_row=footer_row + 1, start_column=start_col, end_row=footer_row + 1, end_column=start_col + 3)
            ws.merge_cells(start_row=footer_row + 2, start_column=start_col, end_row=footer_row + 2, end_column=start_col + 3)
            lc = ws.cell(footer_row + 1, start_col, label)
            vc = ws.cell(footer_row + 2, start_col, value)
            lc.font = Font(size=9, color=muted)
            vc.font = Font(size=14, bold=True, color=navy)
            vc.number_format = "#,##0"

    @staticmethod
    def _format_numbers(wb):
        for name in ("Product Sales", "Monthly Sales", "Cleaned Data"):
            ws = wb[name]
            headers = {c.value: c.column for c in ws[1]}
            for header in ("revenue", "total_revenue", "unit_price"):
                if header in headers:
                    for r in range(2, ws.max_row + 1):
                        ws.cell(r, headers[header]).number_format = "#,##0.00"
            if "date" in headers:
                for r in range(2, ws.max_row + 1):
                    ws.cell(r, headers["date"]).number_format = "yyyy-mm-dd"

    @staticmethod
    def _text_categories(chart, ws, column):
        last = ws.max_row
        values = [str(ws.cell(r, column).value) for r in range(2, last + 1)]
        cache = StrData(ptCount=len(values), pt=[StrVal(idx=i, v=v) for i, v in enumerate(values)])
        letter = get_column_letter(column)
        chart.series[0].cat = AxDataSource(strRef=StrRef(f"'{ws.title}'!${letter}$2:${letter}${last}", strCache=cache))

    @staticmethod
    def _configure_product_chart(chart):
        # Horizontal bar charts use x_axis as the CATEGORY axis in openpyxl,
        # and y_axis as the VALUE axis (despite the visual orientation).
        chart.x_axis.axPos = "l"
        chart.y_axis.axPos = "b"
        chart.x_axis.tickLblPos = "nextTo"
        chart.y_axis.tickLblPos = "nextTo"
        chart.x_axis.delete = False
        chart.y_axis.delete = False
        chart.x_axis.title = None
        chart.y_axis.title = None
        chart.gapWidth = 75
        chart.legend = None
        chart.dLbls = DataLabelList()
        chart.dLbls.showVal = True
        chart.dLbls.showSerName = False
        chart.dLbls.showCatName = False
        chart.dLbls.showLegendKey = False
        chart.dLbls.showPercent = False
        chart.dLbls.showLeaderLines = False
        chart.dLbls.numFmt = "#,##0"
        chart.dLbls.dLblPos = "outEnd"

    @staticmethod
    def _configure_monthly_chart(chart):
        chart.x_axis.axPos = "b"
        chart.y_axis.axPos = "l"
        chart.x_axis.tickLblPos = "nextTo"
        chart.x_axis.delete = False
        chart.y_axis.delete = False
        chart.x_axis.title = None
        chart.y_axis.title = None
        chart.legend = None
        chart.series[0].marker.symbol = "circle"
        chart.series[0].marker.size = 7
        chart.series[0].smooth = False
        chart.dLbls = DataLabelList()
        chart.dLbls.showVal = True
        chart.dLbls.showSerName = False
        chart.dLbls.showCatName = False
        chart.dLbls.showLegendKey = False
        chart.dLbls.showPercent = False
        chart.dLbls.showLeaderLines = False
        chart.dLbls.numFmt = "#,##0"
        chart.dLbls.dLblPos = "t"

    @staticmethod
    def _add_product_chart(ws):
        if ws.max_row < 2:
            return
        chart = BarChart()
        chart.type, chart.grouping, chart.varyColors = "col", "clustered", False
        chart.title, chart.y_axis.title, chart.x_axis.title = "Revenue by Product", "Revenue", "Product"
        chart.style, chart.width, chart.height = 10, 17, 9
        chart.legend = None
        chart.add_data(Reference(ws, min_col=3, min_row=1, max_row=ws.max_row), titles_from_data=True)
        ExcelReporter._text_categories(chart, ws, 1)
        chart.x_axis.axPos, chart.y_axis.axPos = "b", "l"
        chart.x_axis.tickLblPos = "nextTo"
        ws.add_chart(chart, "E2")

    @staticmethod
    def _add_monthly_chart(ws):
        if ws.max_row < 2:
            return
        chart = LineChart()
        chart.title, chart.y_axis.title, chart.x_axis.title = "Monthly Revenue Trend", "Revenue", "Month"
        chart.style, chart.width, chart.height = 13, 17, 9
        chart.legend = None
        chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=ws.max_row), titles_from_data=True)
        ExcelReporter._text_categories(chart, ws, 1)
        ExcelReporter._configure_monthly_chart(chart)
        ws.add_chart(chart, "F2")
