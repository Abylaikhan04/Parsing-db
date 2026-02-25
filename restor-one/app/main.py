from __future__ import annotations

from fastapi import FastAPI

from app.config import settings
from app.db import engine, ping_db

app = FastAPI(title="restor-one")

if settings.app_step >= 4:
    from app.api.restaurants import router as restaurants_router

    app.include_router(restaurants_router)

if settings.app_step >= 6:
    from app.api.menu import router as menu_router

    app.include_router(menu_router)


@app.on_event("startup")
async def _startup() -> None:
    # Step 1: allow running without DB (only /health works).
    # Step 2+: if DB configured, verify connectivity.
    if engine and settings.app_step >= 2:
        await ping_db()

    # Step 3+: create schema in dev mode.
    if engine and settings.app_step >= 3:
        if settings.app_step >= 5:
            # Step 5+: register all tables (Restaurant + Dish + RestaurantMenu)
            from app.models import Base  # noqa: F401
        else:
            # Step 3: only Restaurant table
            from app.models.base import Base  # noqa: F401
            from app.models.restaurant import Restaurant  # noqa: F401

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health():
    return {"status": "ok"}
