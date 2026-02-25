from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Dish, RestaurantMenu
from app.schemas import DishOut, DishSearchResult, MenuItemOut

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("/restaurant/{restaurant_id}", response_model=list[MenuItemOut])
async def get_restaurant_menu(restaurant_id: int, session: AsyncSession = Depends(get_session)):
    stmt = (
        select(RestaurantMenu, Dish)
        .join(Dish, Dish.id == RestaurantMenu.dish_id)
        .where(RestaurantMenu.restaurant_id == restaurant_id)
        .order_by(RestaurantMenu.id.asc())
    )
    res = await session.execute(stmt)

    out: list[MenuItemOut] = []
    for menu_item, dish in res.all():
        out.append(
            MenuItemOut(
                id=menu_item.id,
                restaurant_id=menu_item.restaurant_id,
                dish=DishOut(id=dish.id, name=dish.name, normalized_name=dish.normalized_name),
                price=(float(menu_item.price) if menu_item.price is not None else None),
                currency=menu_item.currency,
                weight=menu_item.weight,
                available=menu_item.available,
            )
        )
    return out


@router.get("/search/dish", response_model=list[DishSearchResult])
async def search_dish(q: str, session: AsyncSession = Depends(get_session)):
    q = q.strip().lower()
    if not q:
        return []

    stmt = (
        select(
            Dish,
            func.count(func.distinct(RestaurantMenu.restaurant_id)).label("restaurants_count"),
        )
        .join(RestaurantMenu, RestaurantMenu.dish_id == Dish.id)
        .where(Dish.normalized_name.ilike(f"%{q}%"))
        .group_by(Dish.id)
        .order_by(func.count(func.distinct(RestaurantMenu.restaurant_id)).desc())
        .limit(50)
    )
    res = await session.execute(stmt)

    out: list[DishSearchResult] = []
    for dish, restaurants_count in res.all():
        out.append(
            DishSearchResult(
                dish=DishOut(id=dish.id, name=dish.name, normalized_name=dish.normalized_name),
                restaurants_count=int(restaurants_count or 0),
            )
        )

    return out
