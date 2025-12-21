from __future__ import annotations

from fastapi import APIRouter, HTTPException
from app.config.settings import settings
from pathlib import Path
import pandas as pd

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("")
async def get_metrics():
    """
    Return metrics pre-processed by etl
    """
    path = Path(settings.metrics_path)
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="Metrics file not found.",
        )

    df = pd.read_parquet(path)
    return df.to_dict(orient="records")
