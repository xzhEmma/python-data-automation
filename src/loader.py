"""Input discovery and loading for CSV/XLSX sales files."""
from __future__ import annotations

import logging
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)


class DataLoader:
    SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}

    def __init__(self, data_dir: str | Path, recursive: bool = False):
        self.data_dir = Path(data_dir)
        self.recursive = recursive

    def get_files(self) -> list[Path]:
        if not self.data_dir.is_dir():
            raise FileNotFoundError(f"Input directory not found: {self.data_dir}")
        iterator = self.data_dir.rglob("*") if self.recursive else self.data_dir.iterdir()
        return sorted(
            p for p in iterator
            if p.is_file() and p.suffix.lower() in self.SUPPORTED_EXTENSIONS
            and not p.name.startswith("~$")
        )

    def read_file(self, file_path: Path) -> pd.DataFrame:
        suffix = file_path.suffix.lower()
        if suffix == ".csv":
            try:
                df = pd.read_csv(file_path, encoding="utf-8-sig")
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, encoding="gb18030")
        elif suffix == ".xlsx":
            df = pd.read_excel(file_path, engine="openpyxl")
        else:
            raise ValueError(f"Unsupported file type: {suffix}")
        df.columns = df.columns.astype(str).str.strip()
        if df.columns.duplicated().any():
            duplicates = df.columns[df.columns.duplicated()].tolist()
            raise ValueError(f"Duplicate column names in {file_path.name}: {duplicates}")
        df["source_file"] = file_path.name
        return df

    def load_all(self, strict: bool = False) -> pd.DataFrame:
        files = self.get_files()
        if not files:
            raise ValueError(f"No CSV or XLSX files found in {self.data_dir}")
        frames, failures = [], []
        for path in files:
            try:
                frame = self.read_file(path)
                if frame.empty:
                    logger.warning("Skipping empty file: %s", path.name)
                    continue
                frames.append(frame)
                logger.info("Loaded %s (%d rows)", path.name, len(frame))
            except Exception as exc:
                failures.append((path, exc))
                logger.exception("Could not load %s", path)
        if strict and failures:
            details = "; ".join(f"{p.name}: {e}" for p, e in failures)
            raise RuntimeError(f"One or more input files failed: {details}")
        if not frames:
            raise ValueError("No valid data could be loaded")
        return pd.concat(frames, ignore_index=True, sort=False)
