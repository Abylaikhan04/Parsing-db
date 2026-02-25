from __future__ import annotations

import argparse
import asyncio
import io
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse
import math

import httpx
from pypdf import PdfReader

# Allow running the script from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.google_places import GooglePlacesClient, PlacesRestaurant


@dataclass
class MenuItem:
    name: str
    price: float | None
    currency: str | None


def _sql_str(value: str | None) -> str:
    if value is None:
        return "NULL"
    escaped = (
        value.replace("\\", "\\\\")
        .replace("\x00", "")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
        .replace("'", "\\'")
    )
    return f"'{escaped}'"


def _sql_num(value: float | int | None) -> str:
    if value is None:
        return "NULL"
    return str(value)


def _extract_max_id(sql_text: str, table: str, col: str = "id") -> int:
    # Very lightweight: find INSERT INTO `table` (...) VALUES (id, ...), (id, ...);
    # We only need a safe starting point; if not found, return 0.
    pattern = re.compile(rf"INSERT INTO `{re.escape(table)}` \(`{re.escape(col)}`.*?\) VALUES", re.IGNORECASE)
    max_id = 0
    for m in pattern.finditer(sql_text):
        start = m.end()
        end = sql_text.find(";", start)
        if end == -1:
            continue
        block = sql_text[start:end]
        for num in re.findall(r"\((\d+)\s*,", block):
            try:
                max_id = max(max_id, int(num))
            except ValueError:
                pass
    return max_id


def _domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""


def _same_site(base: str, other: str) -> bool:
    return _domain(base) == _domain(other) and _domain(base) != ""


def _find_candidate_menu_links(base_url: str, html: str, limit: int = 8) -> list[str]:
    # Simple href extraction; we avoid adding dependencies.
    hrefs = re.findall(r"href=[\"']([^\"']+)[\"']", html, flags=re.IGNORECASE)
    candidates: list[str] = []

    keywords = ["menu", "меню", "meni", "food", "kitchen", "кухня"]

    for href in hrefs:
        href = href.strip()
        if not href or href.startswith("javascript:") or href.startswith("mailto:"):
            continue
        abs_url = urljoin(base_url, href)
        if not _same_site(base_url, abs_url):
            continue
        low = abs_url.lower()
        if any(k in low for k in keywords):
            candidates.append(abs_url)

    # Keep stable unique order
    seen: set[str] = set()
    uniq: list[str] = []
    for u in candidates:
        if u in seen:
            continue
        seen.add(u)
        uniq.append(u)
        if len(uniq) >= limit:
            break

    # Always include base_url first (sometimes menu is embedded on home)
    if base_url not in seen:
        uniq.insert(0, base_url)

    return uniq


def _find_candidate_menu_pdfs(base_url: str, html: str, limit: int = 5) -> list[str]:
    hrefs = re.findall(r"href=[\"']([^\"']+)[\"']", html, flags=re.IGNORECASE)
    candidates: list[str] = []
    keywords = ["menu", "меню", "meni", "food", "kitchen", "кухня"]

    for href in hrefs:
        href = href.strip()
        if not href:
            continue
        abs_url = urljoin(base_url, href)
        if not _same_site(base_url, abs_url):
            continue
        low = abs_url.lower()
        if not low.endswith(".pdf"):
            continue
        if any(k in low for k in keywords):
            candidates.append(abs_url)

    seen: set[str] = set()
    uniq: list[str] = []
    for u in candidates:
        if u in seen:
            continue
        seen.add(u)
        uniq.append(u)
        if len(uniq) >= limit:
            break
    return uniq


def _extract_items_from_text(text: str) -> list[MenuItem]:
    # Very conservative: look for lines like "Dish name ..... 2500".
    # We only use what we can literally see in text.
    items: list[MenuItem] = []
    if not text:
        return items

    # Normalize whitespace
    cleaned = re.sub(r"[\t\u00a0]+", " ", text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in cleaned.splitlines()]
    lines = [ln for ln in lines if ln and len(ln) >= 4]

    price_re = re.compile(r"(?P<name>.{3,}?)\s+(?P<price>\d{2,6})(?:\s*(?:₸|тг|tg|тенге))?\s*$", re.IGNORECASE)
    for ln in lines:
        m = price_re.match(ln)
        if not m:
            continue
        name = m.group("name").strip(" .-•–—")
        if not name or len(name) < 3:
            continue
        try:
            price = float(m.group("price"))
        except Exception:
            price = None
        items.append(MenuItem(name=name, price=price, currency="KZT"))

    # De-dup by (name, price)
    seen: set[tuple[str, float | None]] = set()
    uniq: list[MenuItem] = []
    for it in items:
        key = (it.name.lower(), it.price)
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    return uniq


async def _fetch_bytes(client: httpx.AsyncClient, url: str) -> tuple[bytes | None, str | None]:
    try:
        r = await client.get(url, follow_redirects=True)
        r.raise_for_status()
        return r.content, r.headers.get("content-type", "")
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException:
        return None, None


def _parse_pdf_menu(pdf_bytes: bytes) -> list[MenuItem]:
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
    except Exception:
        return []

    text_parts: list[str] = []
    for page in reader.pages[:10]:
        try:
            t = page.extract_text() or ""
        except Exception:
            t = ""
        if t:
            text_parts.append(t)

    return _extract_items_from_text("\n".join(text_parts))


def _extract_jsonld_blocks(html: str) -> list[Any]:
    blocks: list[Any] = []
    # Non-greedy match for JSON-LD.
    for m in re.finditer(
        r"<script[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    ):
        raw = m.group(1).strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
            blocks.append(parsed)
        except Exception:
            # Some sites embed multiple JSON objects without a surrounding array.
            # Try to split on '}{' as a last resort.
            if "}{" in raw:
                parts = raw.replace("}\n{", "}{").split("}{")
                rebuilt = []
                for i, p in enumerate(parts):
                    if i == 0:
                        p = p + "}"
                    elif i == len(parts) - 1:
                        p = "{" + p
                    else:
                        p = "{" + p + "}"
                    try:
                        rebuilt.append(json.loads(p))
                    except Exception:
                        pass
                if rebuilt:
                    blocks.extend(rebuilt)
    return blocks


def _walk(obj: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(obj, dict):
        found.append(obj)
        for v in obj.values():
            found.extend(_walk(v))
    elif isinstance(obj, list):
        for x in obj:
            found.extend(_walk(x))
    return found


def _as_types(v: Any) -> list[str]:
    if v is None:
        return []
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        out: list[str] = []
        for x in v:
            if isinstance(x, str):
                out.append(x)
        return out
    return []


def _extract_menu_items_from_jsonld(jsonld: Any) -> list[MenuItem]:
    items: list[MenuItem] = []

    for node in _walk(jsonld):
        types = [t.lower() for t in _as_types(node.get("@type"))]
        if not types:
            continue

        # Common patterns: MenuItem, Product, Offer
        if "menuitem" in types or "product" in types:
            name = node.get("name")
            if isinstance(name, dict) and "text" in name:
                name = name.get("text")
            if not isinstance(name, str) or not name.strip():
                continue

            price = None
            currency = None
            offers = node.get("offers")
            if isinstance(offers, dict):
                p = offers.get("price")
                c = offers.get("priceCurrency")
                if isinstance(p, (int, float)):
                    price = float(p)
                elif isinstance(p, str):
                    try:
                        price = float(p.replace(",", "."))
                    except Exception:
                        price = None
                if isinstance(c, str):
                    currency = c
            elif isinstance(offers, list) and offers:
                # take first offer
                first = offers[0]
                if isinstance(first, dict):
                    p = first.get("price")
                    c = first.get("priceCurrency")
                    if isinstance(p, (int, float)):
                        price = float(p)
                    elif isinstance(p, str):
                        try:
                            price = float(p.replace(",", "."))
                        except Exception:
                            price = None
                    if isinstance(c, str):
                        currency = c

            items.append(MenuItem(name=name.strip(), price=price, currency=currency))

    # De-dup by (name, price)
    seen: set[tuple[str, float | None]] = set()
    uniq: list[MenuItem] = []
    for it in items:
        key = (it.name.lower(), it.price)
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)

    return uniq


async def _fetch(client: httpx.AsyncClient, url: str) -> tuple[str | None, str | None]:
    try:
        r = await client.get(url, follow_redirects=True)
        r.raise_for_status()
        ctype = r.headers.get("content-type", "")
        if "text/html" not in ctype and "application/xhtml" not in ctype:
            return None, ctype
        # Try to decode as utf-8; fall back to apparent encoding
        text = r.text
        return text, ctype
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException:
        return None, None


async def _scrape_menu_from_website(website_url: str) -> list[MenuItem]:
    timeout = httpx.Timeout(connect=5.0, read=10.0, write=10.0, pool=5.0)
    async with httpx.AsyncClient(timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}) as client:
        home_html, _ = await _fetch(client, website_url)
        if not home_html:
            return []

        # 1) Try structured JSON-LD from likely menu pages
        links = _find_candidate_menu_links(website_url, home_html, limit=5)
        for url in links:
            html, _ = await _fetch(client, url)
            if not html:
                continue

            jsonlds = _extract_jsonld_blocks(html)
            for j in jsonlds:
                items = _extract_menu_items_from_jsonld(j)
                if len(items) >= 5:
                    return items

        # 2) Try PDF menus if present
        pdfs = _find_candidate_menu_pdfs(website_url, home_html, limit=3)
        for pdf_url in pdfs:
            b, ctype = await _fetch_bytes(client, pdf_url)
            if not b:
                continue
            if ctype and "pdf" not in ctype.lower() and not pdf_url.lower().endswith(".pdf"):
                continue
            items = _parse_pdf_menu(b)
            if len(items) >= 5:
                return items

        return []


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
    parser.add_argument("--dump", type=str, required=True, help="Path to your phpMyAdmin dump .sql")
    parser.add_argument(
        "--cities",
        type=str,
        default="Алматы,Шымкент,Астана",
        help="Список городов через запятую (можно кириллицей).",
    )
    parser.add_argument(
        "--cities-code",
        type=str,
        default=None,
        help="ASCII-алиасы городов через запятую (например: almaty или almaty,astana). "
        "Удобно, если терминал/кодировка ломает кириллицу.",
    )
    parser.add_argument("--query-template", type=str, default="рестораны {city}")
    parser.add_argument(
        "--included-type",
        type=str,
        default="restaurant",
        help="Places includedType (ASCII). Examples: restaurant, cafe, bar. Use 'none' to omit.",
    )
    parser.add_argument(
        "--places-mode",
        type=str,
        default="text",
        choices=["text", "nearby"],
        help="Как искать рестораны в Places: text (searchText) или nearby (searchNearby).",
    )
    parser.add_argument("--radius-m", type=int, default=30000)
    parser.add_argument("--max-pages", type=int, default=2)
    parser.add_argument("--per-page", type=int, default=10)
    parser.add_argument(
        "--max-candidates",
        type=int,
        default=800,
        help="Сколько кандидатов из Places максимум рассмотреть (после дедупа).",
    )
    parser.add_argument(
        "--max-restaurants",
        type=int,
        default=0,
        help="Сколько 'реальных' ресторанов (с меню) сохранить. 0 = без лимита (в пределах кандидатов).",
    )
    parser.add_argument(
        "--min-menu-items",
        type=int,
        default=5,
        help="Минимум позиций, чтобы считать меню 'реальным'.",
    )
    parser.add_argument(
        "--broad-queries",
        action="store_true",
        help="Использовать несколько запросов (рестораны/кафе/бар/кофейня/суши/пицца) для большего охвата.",
    )
    parser.add_argument(
        "--grid",
        action="store_true",
        help="Использовать сетку центров по городу (locationBias) для большего охвата.",
    )
    parser.add_argument("--grid-step-km", type=float, default=6.0, help="Шаг сетки, км")
    parser.add_argument("--grid-radius-km", type=float, default=12.0, help="Радиус сетки, км")
    parser.add_argument("--outdir", type=str, required=True)
    args = parser.parse_args()

    dump_path = Path(args.dump)
    dump_text = dump_path.read_text(encoding="utf-8", errors="replace")

    max_rest_id = _extract_max_id(dump_text, "restaurants", "id")
    max_dish_id = _extract_max_id(dump_text, "dishes", "id")
    max_rel_id = _extract_max_id(dump_text, "restaurant_dishes", "id")

    next_rest_id = max_rest_id + 1
    next_dish_id = max_dish_id + 1
    next_rel_id = max_rel_id + 1

    city_centers = {
        "Алматы": (43.238949, 76.889709),
        "Шымкент": (42.341700, 69.590100),
        "Астана": (51.169400, 71.449100),
        "Нур-Султан": (51.169400, 71.449100),
        "Нұр-Сұлтан": (51.169400, 71.449100),
    }

    city_code_map = {
        "almaty": "Алматы",
        "shymkent": "Шымкент",
        "astana": "Астана",
        "nur-sultan": "Астана",
        "nursultan": "Астана",
    }

    client = GooglePlacesClient()

    included_type: str | None
    if (args.included_type or "").strip().lower() in {"none", "null", ""}:
        included_type = None
    else:
        included_type = str(args.included_type).strip()

    if args.cities_code:
        codes = [c.strip().lower() for c in (args.cities_code or "").split(",") if c.strip()]
        cities = [city_code_map.get(code, code) for code in codes]
    else:
        cities = [c.strip() for c in (args.cities or "").split(",") if c.strip()]

    def _grid_centers(lat: float, lon: float) -> list[tuple[float, float]]:
        if not args.grid:
            return [(lat, lon)]
        step_km = float(args.grid_step_km)
        radius_km = float(args.grid_radius_km)
        if step_km <= 0 or radius_km <= 0:
            return [(lat, lon)]
        centers: list[tuple[float, float]] = []
        # Approx conversions
        dlat = step_km / 111.0
        dlon = step_km / (111.0 * max(0.2, math.cos(math.radians(lat))))
        steps = int(radius_km / step_km)
        for i in range(-steps, steps + 1):
            for j in range(-steps, steps + 1):
                centers.append((lat + i * dlat, lon + j * dlon))
        return centers

    queries_base = [args.query_template]
    if args.broad_queries:
        # Keep it simple and language-local; avoids needing Cyrillic args in terminal.
        queries_base = [
            "рестораны {city}",
            "кафе {city}",
            "бар {city}",
            "кофейня {city}",
            "пицца {city}",
            "суши {city}",
        ]

    # In nearby mode the query string is not used; scan each center once.
    if args.places_mode == "nearby":
        queries_base = ["__nearby__"]

    collected: list[tuple[PlacesRestaurant, str]] = []  # (place, city)
    interrupted: BaseException | None = None

    try:
        for city in cities:
            lat_lon = city_centers.get(city)
            if not lat_lon:
                # If we don't have a center, fall back to a plain query without location bias.
                centers = [(None, None)]
            else:
                centers = _grid_centers(lat_lon[0], lat_lon[1])

            total_centers = len(centers)
            centers_done = 0

            for qt in queries_base:
                query = "" if qt == "__nearby__" else qt.format(city=city)
                for center in centers:
                    centers_done += 1
                    location_bias = None
                    if center[0] is not None and center[1] is not None:
                        lat, lon = center
                        location_bias = {
                            "circle": {
                                "center": {"latitude": lat, "longitude": lon},
                                "radius": float(args.radius_m),
                            }
                        }

                    try:
                        if args.places_mode == "nearby" and location_bias:
                            c = location_bias["circle"]["center"]
                            places = await client.search_nearby_all_pages(
                                latitude=float(c["latitude"]),
                                longitude=float(c["longitude"]),
                                radius_m=float(location_bias["circle"]["radius"]),
                                included_type=included_type,
                                max_pages=args.max_pages,
                                per_page=args.per_page,
                            )
                        else:
                            places = await client.search_restaurants_all_pages(
                                query,
                                included_type=included_type,
                                location_bias=location_bias,
                                max_pages=args.max_pages,
                                per_page=args.per_page,
                            )
                    except (KeyboardInterrupt, SystemExit):
                        raise
                    except BaseException:
                        places = []

                    if centers_done == 1 or centers_done % 10 == 0:
                        mode = args.places_mode
                        qinfo = f" query={query!r}" if query else ""
                        print(
                            f"Places progress: city={city} mode={mode}{qinfo} center={centers_done}/{total_centers} got={len(places)}"
                        )
                    for p in places:
                        collected.append((p, city))
    except BaseException as e:
        interrupted = e

    # Unique by (name, address)
    uniq: list[tuple[PlacesRestaurant, str]] = []
    seen_key: set[tuple[str, str]] = set()
    for p, city in collected:
        name = (p.name or "").strip()
        addr = (p.address or "").strip()
        if not name:
            continue
        key = (name.lower(), addr.lower())
        if key in seen_key:
            continue
        seen_key.add(key)
        uniq.append((p, city))
        if args.max_candidates and len(uniq) >= args.max_candidates:
            break

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    restaurants_rows: list[str] = []
    dishes_rows: list[str] = []
    rel_rows: list[str] = []

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    try:
        kept_restaurants = 0
        seen_candidates = 0
        with_website = 0
        attempted_scrapes = 0
        accepted_with_menu = 0
        for place, city in uniq:
            seen_candidates += 1
            website = getattr(place, "website", None)
            if not website:
                continue
            with_website += 1

            if seen_candidates % 50 == 0:
                print(
                    "Progress: "
                    f"seen={seen_candidates} with_website={with_website} attempted={attempted_scrapes} accepted={accepted_with_menu}"
                )

            try:
                attempted_scrapes += 1
                menu_items = await asyncio.wait_for(_scrape_menu_from_website(website), timeout=18.0)
            except asyncio.TimeoutError:
                continue
            except (KeyboardInterrupt, SystemExit):
                raise
            except BaseException:
                continue

            if len(menu_items) < int(args.min_menu_items or 0):
                # Not enough evidence of a real structured menu
                continue

            rest_id = next_rest_id
            next_rest_id += 1

            rest_type = _guess_rest_type(getattr(place, "types", None))
            phone = getattr(place, "phone", None)

            restaurants_rows.append(
                "(" + ", ".join(
                    [
                        str(rest_id),
                        _sql_str(place.name),
                        _sql_str(place.address),
                        _sql_str(phone),
                        _sql_str(rest_type),
                        "NULL",
                        _sql_num(place.rating),
                        "NULL",
                        "NULL",
                        "'auto'",
                        _sql_num(place.latitude),
                        _sql_num(place.longitude),
                        f"'{now}'",
                        "NULL",
                        "'pending'",
                        "'pending'",
                        "NULL",
                        "NULL",
                        "NULL",
                        "NULL",
                        "NULL",
                    ]
                ) + ")"
            )

            kept_restaurants += 1
            accepted_with_menu += 1
            if args.max_restaurants and kept_restaurants >= args.max_restaurants:
                break

            for mi in menu_items:
                dish_id = next_dish_id
                next_dish_id += 1

                dishes_rows.append(
                    "(" + ", ".join(
                        [
                            str(dish_id),
                            _sql_str(mi.name),
                            "NULL",
                            _sql_str(city),
                            _sql_num(mi.price),
                            "NULL",
                            "NULL",
                            f"'{now}'",
                        ]
                    ) + ")"
                )

                rel_id = next_rel_id
                next_rel_id += 1
                rel_rows.append(f"({rel_id}, {rest_id}, {dish_id})")
    except BaseException as e:
        interrupted = e

    # Write 3 files
    def write_file(filename: str, content: str) -> None:
        (outdir / filename).write_text(content, encoding="utf-8")

    common_header = "\n".join(
        [
            "-- Real restaurants + real menus (best-effort)",
            "-- Source: Google Places (restaurants) + restaurant websites (JSON-LD menu)",
            f"-- UTC generated_at: {now}",
            "",
            "SET SQL_MODE = \"NO_AUTO_VALUE_ON_ZERO\";",
            "START TRANSACTION;",
            "SET time_zone = \"+00:00\";",
            "/*!40101 SET NAMES utf8mb4 */;",
            "",
        ]
    )

    # restaurants
    if restaurants_rows:
        rest_sql = (
            common_header
            + "INSERT INTO `restaurants` (`id`,`name`,`address`,`phone`,`type`,`cuisines`,`rating`,`avg_price_auto`,`avg_price_manual`,`avg_price_source`,`latitude`,`longitude`,`created_at`,`img_url`,`status`,`business_status`,`rejection_reason`,`verified_at`,`verified_by`,`bin`,`owner_name`) VALUES\n"
            + ",\n".join(restaurants_rows)
            + ";\nCOMMIT;\n"
        )
    else:
        rest_sql = common_header + "-- No restaurants with real menus found under current rules\nCOMMIT;\n"

    # dishes
    if dishes_rows:
        dishes_sql = (
            common_header
            + "INSERT INTO `dishes` (`id`,`name`,`category`,`cuisines`,`price`,`ingredients`,`image_url`,`created_at`) VALUES\n"
            + ",\n".join(dishes_rows)
            + ";\nCOMMIT;\n"
        )
    else:
        dishes_sql = common_header + "-- No dishes extracted\nCOMMIT;\n"

    # relations
    if rel_rows:
        rel_sql = (
            common_header
            + "INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES\n"
            + ",\n".join(rel_rows)
            + ";\nCOMMIT;\n"
        )
    else:
        rel_sql = common_header + "-- No relations extracted\nCOMMIT;\n"

    write_file("05_real_restaurants_from_places.sql", rest_sql)
    write_file("06_real_dishes_from_websites.sql", dishes_sql)
    write_file("07_real_restaurant_dishes_links.sql", rel_sql)

    print("Done")
    print(f"restaurants: {len(restaurants_rows)}")
    print(f"dishes: {len(dishes_rows)}")
    print(f"links: {len(rel_rows)}")

    if interrupted:
        print(f"Interrupted: {type(interrupted).__name__}")

    raise SystemExit(0)


if __name__ == "__main__":
    asyncio.run(main())
