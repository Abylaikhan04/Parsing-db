from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Restaurant
from app.schemas import RestaurantOut

router = APIRouter(prefix="/restaurants", tags=["restaurants"])


@router.get("", response_model=list[RestaurantOut])
async def list_restaurants(session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(Restaurant).order_by(Restaurant.id.desc()))
    items = res.scalars().all()
    return [
        RestaurantOut(
            id=r.id,
            name=r.name,
            address=r.address,
            city=r.city,
            latitude=r.latitude,
            longitude=r.longitude,
            rating=r.rating,
            external_place_id=r.external_place_id,
        )
        for r in items
    ]
