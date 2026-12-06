
from pathlib import Path
import pandas as pd

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

january = pd.DataFrame({
    "order_id": [1001, 1002, 1003, 1004],
    "date": [
        "2026-01-02", "2026-01-05",
        "2026-01-12", "2026-01-20"
    ],
    "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
    "quantity": [1, 2, 1, 1],
    "unit_price": [850, 25, 75, 220]
})

february = pd.DataFrame({
    "order_id": [1005, 1006, 1007],
    "date": [
        "2026-02-03", "2026-02-10", "2026-02-18"
    ],
    "product": ["Laptop", "Mouse", "Monitor"],
    "quantity": [1, 3, 2],
    "unit_price": [850, 25, 220]
})

january.to_csv(
    data_dir / "orders_january.csv",
    index=False,
    encoding="utf-8-sig"
)

february.to_excel(
    data_dir / "orders_february.xlsx",
    index=False
)

print("Sample data generated successfully!")
