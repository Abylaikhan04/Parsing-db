from __future__ import annotations

import argparse
import asyncio

import sys
from pathlib import Path

from sqlalchemy import select

# Allow running the script from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal, engine
from app.models import Base, Restaurant
from app.services.google_places import GooglePlacesClient


async def _ensure_schema() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--query",
        type=str,
        required=False,
        help="Произвольный текстовый запрос для Places (legacy режим)",
    )
    parser.add_argument(
        "--city",
        type=str,
        required=False,
        help="Город для legacy режима (запишется в restaurants.city)",
    )
    parser.add_argument(
        "--cities",
        type=str,
        default="Алматы,Шымкент,Астана",
        help="Список городов через запятую. По умолчанию: Алматы,Шымкент,Астана",
    )
    parser.add_argument(
        "--query-template",
        type=str,
        default="рестораны {city}",
        help='Шаблон запроса. Используйте {city}. По умолчанию: "рестораны {city}"',
    )
    parser.add_argument("--radius-m", type=int, default=20000, help="Радиус поиска от центра города")
    parser.add_argument("--max-pages", type=int, default=3, help="Сколько страниц Places запрашивать")
    parser.add_argument("--per-page", type=int, default=20, help="Сколько результатов на страницу")
    args = parser.parse_args()

    if not engine or not SessionLocal:
        raise SystemExit("DATABASE_URL is not set (see .env.example)")

    await _ensure_schema()

    client = GooglePlacesClient()

    inserted = 0
    skipped_existing = 0
    fetched_total = 0

    city_centers = {
        "Алматы": (43.238949, 76.889709),
        "Шымкент": (42.341700, 69.590100),
        "Астана": (51.169400, 71.449100),
        "Нур-Султан": (51.169400, 71.449100),
        "Нұр-Сұлтан": (51.169400, 71.449100),
    }

    async with SessionLocal() as session:
        existing_ids_rows = await session.execute(
            select(Restaurant.external_place_id).where(Restaurant.external_place_id.is_not(None))
        )
        existing_place_ids = {row[0] for row in existing_ids_rows.all() if row[0]}

        tasks: list[tuple[str, str | None, dict | None]] = []
        if args.query:
            tasks.append((args.query, args.city, None))
        else:
            cities = [c.strip() for c in (args.cities or "").split(",") if c.strip()]
            for city in cities:
                lat_lon = city_centers.get(city)
                location_bias = None
                if lat_lon:
                    lat, lon = lat_lon
                    location_bias = {
                        "circle": {
                            "center": {"latitude": lat, "longitude": lon},
                            "radius": float(args.radius_m),
                        }
                    }
                query = args.query_template.format(city=city)
                tasks.append((query, city, location_bias))

        for query, city, location_bias in tasks:
            print(f"\n=== City: {city or '-'} ===")
            print(f"Query: {query}")
            if location_bias:
                print(f"LocationBias: {location_bias}")
            places = await client.search_restaurants_all_pages(
                query,
                location_bias=location_bias,
                max_pages=args.max_pages,
                per_page=args.per_page,
            )

            fetched_total += len(places)
            print(f"Fetched: {len(places)}")

            for p in places:
                if not p.external_place_id:
                    continue

                if p.external_place_id in existing_place_ids:
                    skipped_existing += 1
                    continue

                restaurant = Restaurant(
                    name=p.name,
                    address=p.address,
                    city=city,
                    latitude=p.latitude,
                    longitude=p.longitude,
                    rating=p.rating,
                    external_place_id=p.external_place_id,
                )
                session.add(restaurant)
                existing_place_ids.add(p.external_place_id)
                inserted += 1

        await session.commit()

    print("\n=== Done ===")
    print(f"Fetched total: {fetched_total}")
    print(f"Inserted: {inserted}")
    print(f"Skipped existing: {skipped_existing}")


if __name__ == "__main__":
    asyncio.run(main())
