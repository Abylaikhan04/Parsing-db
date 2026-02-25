from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

import sys

# Allow running the script from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select

from app.db import SessionLocal, engine
from app.models import Base, Dish, Restaurant, RestaurantMenu
from app.services.menu_parser import parse_structured_menu
from app.services.normalizer import normalize_dish_name


async def _ensure_schema() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--restaurant-id", type=int, required=True)
    parser.add_argument("--file", type=str, required=True)
    args = parser.parse_args()

    await _ensure_schema()

    payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
    items = parse_structured_menu(payload)

    async with SessionLocal() as session:
        restaurant = await session.get(Restaurant, args.restaurant_id)
        if not restaurant:
            raise SystemExit(f"Restaurant id={args.restaurant_id} not found")

        for item in items:
            norm = normalize_dish_name(item.name)

            existing = await session.execute(select(Dish).where(Dish.normalized_name == norm).limit(1))
            dish = existing.scalars().first()
            if not dish:
                dish = Dish(name=item.name, normalized_name=norm)
                session.add(dish)
                await session.flush()

            menu_row = RestaurantMenu(
                restaurant_id=restaurant.id,
                dish_id=dish.id,
                price=item.price,
                currency=item.currency,
                weight=item.weight,
                available=item.available,
            )
            session.add(menu_row)

        await session.commit()


if __name__ == "__main__":
    asyncio.run(main())
