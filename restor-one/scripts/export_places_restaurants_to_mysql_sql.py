from __future__ import annotations

import argparse
import asyncio
from datetime import datetime
from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.google_places import GooglePlacesClient


def _sql_str(value: str | None) -> str:
    if value is None:
        return "NULL"
    # MySQL string literal escaping (minimal)
    escaped = (
        value.replace("\\", "\\\\")
        .replace("\x00", "")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
        .replace("'", "\\'")
    )
    return f"'{escaped}'"


def _sql_decimal(value: float | None) -> str:
    if value is None:
        return "NULL"
    return str(round(float(value), 8))


def _guess_rest_type(types: list[str] | None) -> str | None:
    if not types:
        return None
    t = set(types)
    if "restaurant" in t:
        return "Ресторан"
    if "cafe" in t:
        return "Кафе"
    if "bar" in t:
        return "Бар"
    if "meal_takeaway" in t or "meal_delivery" in t:
        return "Доставка"
    return None


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cities", type=str, default="Алматы,Шымкент,Астана")
    parser.add_argument("--query-template", type=str, default="рестораны {city}")
    parser.add_argument("--radius-m", type=int, default=30000)
    parser.add_argument("--max-pages", type=int, default=5)
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--out", type=str, required=True, help="Output .sql file")
    args = parser.parse_args()

    city_centers = {
        "Алматы": (43.238949, 76.889709),
        "Шымкент": (42.341700, 69.590100),
        "Астана": (51.169400, 71.449100),
        "Нур-Султан": (51.169400, 71.449100),
        "Нұр-Сұлтан": (51.169400, 71.449100),
    }

    client = GooglePlacesClient()

    cities = [c.strip() for c in (args.cities or "").split(",") if c.strip()]
    rows: list[dict] = []
    seen_key: set[tuple[str, str]] = set()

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
        places = await client.search_restaurants_all_pages(
            query,
            location_bias=location_bias,
            max_pages=args.max_pages,
            per_page=args.per_page,
        )

        for p in places:
            name = (p.name or "").strip()
            address = (p.address or "").strip()
            if not name:
                continue
            key = (name.lower(), address.lower())
            if key in seen_key:
                continue
            seen_key.add(key)

            rows.append(
                {
                    "name": name,
                    "address": p.address,
                    "phone": p.phone,
                    "type": _guess_rest_type(p.types),
                    "cuisines": None,
                    "rating": p.rating,
                    "latitude": p.latitude,
                    "longitude": p.longitude,
                    "img_url": None,
                    "status": "pending",
                    "business_status": "pending",
                }
            )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    header = "\n".join(
        [
            "-- Generated from Google Places (places:searchText)",
            f"-- UTC generated_at: {now}",
            "-- Target: MariaDB/MySQL (phpMyAdmin import)",
            "",
            "SET SQL_MODE = \"NO_AUTO_VALUE_ON_ZERO\";",
            "START TRANSACTION;",
            "SET time_zone = \"+00:00\";",
            "/*!40101 SET NAMES utf8mb4 */;",
            "",
        ]
    )

    cols = [
        "name",
        "address",
        "phone",
        "type",
        "cuisines",
        "rating",
        "avg_price_auto",
        "avg_price_manual",
        "avg_price_source",
        "latitude",
        "longitude",
        "img_url",
        "status",
        "business_status",
        "rejection_reason",
        "verified_at",
        "verified_by",
        "bin",
        "owner_name",
    ]

    values_sql: list[str] = []
    for r in rows:
        values_sql.append(
            "(" +
            ", ".join(
                [
                    _sql_str(r["name"]),
                    _sql_str(r["address"]),
                    _sql_str(r["phone"]),
                    _sql_str(r["type"]),
                    _sql_str(r["cuisines"]),
                    _sql_decimal(r["rating"]),
                    "NULL",
                    "NULL",
                    "'auto'",
                    _sql_decimal(r["latitude"]),
                    _sql_decimal(r["longitude"]),
                    _sql_str(r["img_url"]),
                    _sql_str(r["status"]),
                    _sql_str(r["business_status"]),
                    "NULL",
                    "NULL",
                    "NULL",
                    "NULL",
                    "NULL",
                ]
            )
            + ")"
        )

    chunks: list[str] = []
    chunk_size = 200
    for i in range(0, len(values_sql), chunk_size):
        chunk = values_sql[i : i + chunk_size]
        chunks.append(
            "INSERT INTO `restaurants` (" + ", ".join(f"`{c}`" for c in cols) + ") VALUES\n"
            + ",\n".join(chunk)
            + ";\n"
        )

    footer = "\n".join(["COMMIT;", ""])

    out_path.write_text(header + "\n".join(chunks) + footer, encoding="utf-8")
    print(f"Generated: {out_path}")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    asyncio.run(main())
