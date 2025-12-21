from fastapi import APIRouter

from app.api.tickets import router as tickets_router
from app.api.metrics import router as metrics_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(tickets_router)
api_router.include_router(metrics_router)
