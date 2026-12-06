"""Sales metrics and aggregations."""
from __future__ import annotations
import pandas as pd


class DataAnalyzer:
    REQUIRED = {"order_id", "date", "product", "quantity", "revenue"}

    def __init__(self, df: pd.DataFrame):
        missing = self.REQUIRED - set(df.columns)
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")
        self.df = df.copy()

    def get_summary(self) -> dict:
        df = self.df
        orders = df.groupby("order_id")["revenue"].sum()
        return {
            "total_orders": int(df["order_id"].nunique()),
            "total_revenue": round(float(df["revenue"].sum()), 2),
            "total_units": float(df["quantity"].sum()),
            "average_order_value": round(float(orders.mean()), 2) if len(orders) else 0.0,
        }

    def sales_by_product(self) -> pd.DataFrame:
        return (self.df.groupby("product", as_index=False)
                .agg(total_quantity=("quantity", "sum"), total_revenue=("revenue", "sum"))
                .sort_values(["total_revenue", "product"], ascending=[False, True])
                .reset_index(drop=True))

    def sales_by_month(self) -> pd.DataFrame:
        df = self.df.copy()
        df["month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
        return (df.groupby("month", as_index=False)
                .agg(total_revenue=("revenue", "sum"), total_quantity=("quantity", "sum"),
                     total_orders=("order_id", "nunique"))
                .sort_values("month").reset_index(drop=True))
