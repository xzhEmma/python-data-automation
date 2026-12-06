"""Validate and clean order-level sales data."""
from __future__ import annotations

import pandas as pd


class DataCleaner:
    """Clean sales data under an explicit one-row-per-order assumption.

    Duplicate order IDs are treated as duplicate orders and the first row is kept.
    If a source contains multiple line items per order, provide a line_item_id and
    change the deduplication key before using this cleaner.
    """

    REQUIRED_COLUMNS = ["order_id", "date", "product", "quantity", "unit_price"]

    def __init__(self, df: pd.DataFrame):
        self.original = df.copy()
        self.report: dict[str, int] = {}
        self.rejected = pd.DataFrame()

    def clean(self) -> pd.DataFrame:
        df = self.original.copy()
        missing_columns = [c for c in self.REQUIRED_COLUMNS if c not in df.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")

        self.report = {"original_rows": int(len(df))}
        # Normalize text fields before validation.
        for col in ("order_id", "product"):
            df[col] = df[col].astype("string").str.strip()
            df[col] = df[col].replace("", pd.NA)

        missing_mask = df[self.REQUIRED_COLUMNS].isna().any(axis=1)
        missing_rows = df.loc[missing_mask].copy()
        df = df.loc[~missing_mask].copy()
        self.report["missing_rows_removed"] = int(len(missing_rows))

        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

        invalid_mask = (
            df["date"].isna()
            | df["quantity"].isna()
            | df["unit_price"].isna()
            | (df["quantity"] <= 0)
            | (df["unit_price"] < 0)
        )
        invalid_rows = df.loc[invalid_mask].copy()
        df = df.loc[~invalid_mask].copy()
        self.report["invalid_rows_removed"] = int(len(invalid_rows))

        duplicate_mask = df.duplicated(subset=["order_id"], keep="first")
        duplicate_rows = df.loc[duplicate_mask].copy()
        df = df.loc[~duplicate_mask].copy()
        self.report["duplicate_orders_removed"] = int(len(duplicate_rows))

        df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
        df = df.sort_values(["date", "order_id"], kind="stable").reset_index(drop=True)

        self.rejected = pd.concat(
            [missing_rows.assign(rejection_reason="missing_required_value"),
             invalid_rows.assign(rejection_reason="invalid_date_or_numeric_value"),
             duplicate_rows.assign(rejection_reason="duplicate_order_id")],
            ignore_index=True,
            sort=False,
        )
        self.report["final_rows"] = int(len(df))
        self.report["rejected_rows"] = int(len(self.rejected))
        self.report["rows_reconciled"] = int(
            self.report["original_rows"] == self.report["final_rows"] + self.report["rejected_rows"]
        )
        return df

    def get_report(self) -> dict[str, int]:
        return self.report.copy()

    def get_rejected(self) -> pd.DataFrame:
        return self.rejected.copy()
