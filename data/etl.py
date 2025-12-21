from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("etl_process")


RAW_PATH = Path("data/raw/customer_support_tickets.csv")
PROCESSED_PATH = Path("data/processed/metrics.parquet")


DATE_CANDIDATES = [
    "Date of Purchase",
    "First Response Time",
]
CATEGORY_CANDIDATES = [
    "Ticket Type",
    "Ticket Channel",
    "Product Purchased",
]


def _pick_first_existing(columns: list[str], candidates: list[str]) -> Optional[str]:
    """Return the first candidate column name that exists in `columns`."""
    colset = set(columns)
    for c in candidates:
        if c in colset:
            return c
    return None


def load_dataset(path: Path) -> pd.DataFrame:
    """
    Load Kaggle dataset (CSV) with basic safety checks.
    """
    if not path.exists():
        logger.error(f"Dataset file missing at: {path.resolve()}")
        raise FileNotFoundError(f"Dataset not found: {path.resolve()}")

    try:
        df = pd.read_csv(path)
        logger.info(f"Dataset loaded successfully from {path.name}")
    except Exception as exc:
        logger.error(f"Failed to read CSV file: {exc}")
        raise ValueError(f"Failed to read CSV: {exc}") from exc

    if df.empty:
        logger.warning("The loaded dataset is empty")
        raise ValueError("Dataset is empty")

    return df


def normalize_datetime_series(df: pd.DataFrame, date_col: str) -> pd.Series:
    """
    Parse a column into datetime safely.
    """
    s = pd.to_datetime(df[date_col], errors="coerce", utc=False)
    return s


def metric_tickets_per_day(dates: pd.Series) -> pd.DataFrame:
    """
    Build metric: tickets per day.
    Output columns: metric, date, count
    """
    counts = (
        dates.dropna()
        .dt.date
        .value_counts()
        .rename("count")
        .reset_index()
    )

    first_col = counts.columns[0]
    counts = counts.rename(columns={first_col: "date"})

    counts = counts.sort_values("date")
    counts.insert(0, "metric", "tickets_per_day")
    return counts[["metric", "date", "count"]]


def metric_top_categories(series: pd.Series, metric_name: str, colname: str) -> pd.DataFrame:
    """
    Build metric: top categories.
    Output columns: metric, <colname>, count
    """
    out = (
        series.fillna("Unknown")
        .astype(str)
        .value_counts()
        .rename("count")
        .reset_index()
    )
    first_col = out.columns[0]
    out = out.rename(columns={first_col: colname})

    out.insert(0, "metric", metric_name)
    return out[["metric", colname, "count"]]


def main() -> None:
    """
    ETL entrypoint:
    - reads raw CSV
    - selects date + category columns
    - generates metrics
    - saves parquet
    """
    try:
        df = load_dataset(RAW_PATH)

        date_col = _pick_first_existing(list(df.columns), DATE_CANDIDATES)
        if not date_col:
            raise ValueError(
                f"No supported date column found. Candidates: {DATE_CANDIDATES}. "
                f"Columns available: {list(df.columns)}"
            )

        category_col = _pick_first_existing(list(df.columns), CATEGORY_CANDIDATES)
        if not category_col:
            raise ValueError(
                f"No supported category column found. Candidates: {CATEGORY_CANDIDATES}. "
                f"Columns available: {list(df.columns)}"
            )

        dates = normalize_datetime_series(df, date_col)

        m1 = metric_tickets_per_day(dates)
        m2 = metric_top_categories(df[category_col], "top_categories", "category")

        metrics = pd.concat([m1, m2], ignore_index=True)

        PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
        metrics.to_parquet(PROCESSED_PATH, index=False)

        logger.info(f"ETL Complete: metrics.parquet generated at {PROCESSED_PATH}")
        logger.info(f"Summary: processed {len(metrics)} metric rows")
        
    except Exception as e:
        logger.critical(f"ETL Pipeline failed: {e}") #
        raise


if __name__ == "__main__":
    main()
