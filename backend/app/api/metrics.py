from __future__ import annotations

from datetime import date
from fastapi import APIRouter, HTTPException, Query, Depends

from app.config.settings import settings
from app.services.metrics_service import MetricsService


router = APIRouter(prefix="/metrics", tags=["metrics"])


def get_metrics_service():
    return MetricsService(settings.metrics_path)


@router.get("")
async def get_metrics(
    limit: int = Query(default=None, ge=1, le=5000),
    date_from: date | None = Query(default=None, alias="from"),
    date_to: date | None = Query(default=None, alias="to"),
    service: MetricsService = Depends(get_metrics_service)
):
    """
    Return metrics pre-processed by etl
    """
    try:
        return service.query(
            limit=limit,
            date_from=date_from.isoformat() if date_from else None,
            date_to=date_to.isoformat() if date_to else None,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
