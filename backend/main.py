from __future__ import annotations
import logging

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import Base, engine, AsyncSessionLocal
from app.api.router import api_router
from app.config.cors import cors_config
from app.services.seed_service import seed_if_empty

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Mini Inbox API", version="1.0.0")

app.add_middleware(**cors_config)

app.include_router(api_router)

@app.on_event("startup")
async def on_startup() -> None:
    """
    Create tables and Insert seeds when start application
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        await seed_if_empty(session)


@app.get("/health")
async def health():
    return {"status": "ok"}
