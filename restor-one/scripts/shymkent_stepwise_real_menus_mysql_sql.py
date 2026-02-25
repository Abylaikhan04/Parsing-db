from __future__ import annotations

import argparse
import asyncio
import io
import html as html_lib
import json
import math
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    PdfReader = None
    HAS_PYPDF = False

# Allow running the script from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.google_places import GooglePlacesClient, PlacesRestaurant


@dataclass(frozen=True)
class RestaurantCandidate:
    id: int
    city: str
    place: PlacesRestaurant


@dataclass(frozen=True)
class MenuItem:
    name: str
    price: float | None
    category: str | None
    image_url: str | None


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
    pattern = re.compile(
        rf"INSERT INTO `{re.escape(table)}`\s*\(`{re.escape(col)}`.*?\)\s*VALUES",
        re.IGNORECASE | re.DOTALL,
    )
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


def _photo_media_ref(photo_name: str) -> str:
    """Reference string for a Places photo.

    We store the photo resource name (e.g. "places/.../photos/...") as img_url.
    Downloading image bytes later requires calling the Places Photos media endpoint
    with your Google Places API key.
    """

    return (photo_name or "").strip()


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


def _domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""


def _same_site(base: str, other: str) -> bool:
    return _domain(base) == _domain(other) and _domain(base) != ""


def _find_candidate_menu_links(base_url: str, html: str, limit: int = 8) -> list[str]:
    hrefs = re.findall(r"href=[\"']([^\"']+)[\"']", html, flags=re.IGNORECASE)
    candidates: list[str] = []

    keywords = ["menu", "меню", "meni", "food", "kitchen", "кухня", "delivery", "доставка"]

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

    seen: set[str] = set()
    uniq: list[str] = []
    for u in candidates:
        if u in seen:
            continue
        seen.add(u)
        uniq.append(u)
        if len(uniq) >= limit:
            break

    if base_url not in seen:
        uniq.insert(0, base_url)

    return uniq


def _find_candidate_menu_pdfs(base_url: str, html: str, limit: int = 5) -> list[str]:
    hrefs = re.findall(r"href=[\"']([^\"']+)[\"']", html, flags=re.IGNORECASE)
    candidates: list[str] = []
    keywords = ["menu", "меню", "meni", "food", "kitchen", "кухня", "delivery", "доставка"]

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


def _extract_jsonld_blocks(html: str) -> list[Any]:
    blocks: list[Any] = []
    for m in re.finditer(
        r"<script[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    ):
        raw = m.group(1).strip()
        if not raw:
            continue
        try:
            blocks.append(json.loads(raw))
        except Exception:
            # Sometimes multiple JSON objects are concatenated.
            if "}{" in raw:
                parts = raw.replace("}\n{", "}{").split("}{")
                rebuilt: list[Any] = []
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


def _coerce_price(v: Any) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip()
        s = s.replace("\u00a0", " ")
        s = re.sub(r"[^0-9.,]", "", s)
        if not s:
            return None
        s = s.replace(",", ".")
        try:
            return float(s)
        except Exception:
            return None
    return None


def _coerce_image(v: Any) -> str | None:
    if v is None:
        return None
    if isinstance(v, str) and v.strip():
        return v.strip()
    if isinstance(v, list) and v:
        for x in v:
            if isinstance(x, str) and x.strip():
                return x.strip()
    if isinstance(v, dict):
        # Sometimes: {"url": "..."}
        u = v.get("url")
        if isinstance(u, str) and u.strip():
            return u.strip()
    return None


def _extract_og_image(base_url: str, html: str) -> str | None:
    # Prefer og:image then twitter:image.
    patterns = [
        r"<meta[^>]+property=[\"']og:image[\"'][^>]+content=[\"']([^\"']+)[\"']",
        r"<meta[^>]+name=[\"']og:image[\"'][^>]+content=[\"']([^\"']+)[\"']",
        r"<meta[^>]+name=[\"']twitter:image[\"'][^>]+content=[\"']([^\"']+)[\"']",
        r"<meta[^>]+property=[\"']twitter:image[\"'][^>]+content=[\"']([^\"']+)[\"']",
    ]
    for p in patterns:
        m = re.search(p, html, flags=re.IGNORECASE)
        if not m:
            continue
        url = html_lib.unescape(m.group(1).strip())
        if not url:
            continue
        abs_url = urljoin(base_url, url)
        if abs_url.lower().startswith("data:"):
            return None
        return abs_url

    # Very last fallback: first <img src>
    m2 = re.search(r"<img[^>]+src=[\"']([^\"']+)[\"']", html, flags=re.IGNORECASE)
    if m2:
        abs_url = urljoin(base_url, html_lib.unescape(m2.group(1).strip()))
        if abs_url.lower().startswith("data:"):
            return None
        return abs_url

    return None


def _html_to_text(html: str) -> str:
    # Remove scripts/styles and tags; keep a lot of separators for line-based parsing.
    cleaned = re.sub(r"<script[^>]*>.*?</script>", "\n", html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<style[^>]*>.*?</style>", "\n", cleaned, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", "\n", cleaned)
    cleaned = html_lib.unescape(cleaned)
    cleaned = re.sub(r"\n{2,}", "\n", cleaned)
    return cleaned


def _extract_items_from_text(text: str, *, require_currency: bool = False) -> list[tuple[str, float]]:
    if not text:
        return []

    cleaned = re.sub(r"[\t\u00a0]+", " ", text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in cleaned.splitlines()]
    lines = [ln for ln in lines if ln and len(ln) >= 4]

    # Very conservative line matcher: "Name .... 2500" with optional/required KZT marker.
    if require_currency:
        price_re = re.compile(
            r"(?P<name>.{3,}?)\s+(?P<price>\d{2,6})\s*(?:₸|тг|tg|тенге)\s*$",
            re.IGNORECASE,
        )
    else:
        price_re = re.compile(
            r"(?P<name>.{3,}?)\s+(?P<price>\d{2,6})(?:\s*(?:₸|тг|tg|тенге))?\s*$",
            re.IGNORECASE,
        )

    items: list[tuple[str, float]] = []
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
            continue
        items.append((name, price))

    seen: set[tuple[str, float]] = set()
    uniq: list[tuple[str, float]] = []
    for n, p in items:
        k = (n.lower(), p)
        if k in seen:
            continue
        seen.add(k)
        uniq.append((n, p))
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
    if not HAS_PYPDF:
        return []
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

    raw_items = _extract_items_from_text("\n".join(text_parts), require_currency=False)
    return [MenuItem(name=n, price=float(p), category="Основное", image_url=None) for n, p in raw_items]


def _extract_menu_items_from_jsonld(jsonld: Any) -> list[MenuItem]:
    items: list[MenuItem] = []

    # We try to capture category from MenuSection.name when possible.
    for node in _walk(jsonld):
        types = [t.lower() for t in _as_types(node.get("@type"))]
        if not types:
            continue

        # MenuSection -> hasMenuItem
        if "menusection" in types:
            cat = node.get("name")
            if not isinstance(cat, str) or not cat.strip():
                cat = None
            cat = cat.strip() if isinstance(cat, str) else None
            has_items = node.get("hasMenuItem") or node.get("hasMenuItems")
            if isinstance(has_items, dict):
                has_items = [has_items]
            if isinstance(has_items, list):
                for it in has_items:
                    if not isinstance(it, dict):
                        continue
                    name = it.get("name")
                    if not isinstance(name, str) or not name.strip():
                        continue
                    offers = it.get("offers")
                    price: float | None = None
                    if isinstance(offers, dict):
                        price = _coerce_price(offers.get("price"))
                    elif isinstance(offers, list) and offers:
                        if isinstance(offers[0], dict):
                            price = _coerce_price(offers[0].get("price"))
                    image = _coerce_image(it.get("image"))
                    items.append(
                        MenuItem(
                            name=name.strip(),
                            price=float(price) if price is not None else None,
                            category=cat,
                            image_url=image,
                        )
                    )

        # Direct MenuItem / Product nodes
        if "menuitem" in types or "product" in types:
            name = node.get("name")
            if not isinstance(name, str) or not name.strip():
                continue

            category = node.get("category")
            if not isinstance(category, str) or not category.strip():
                category = None

            offers = node.get("offers")
            price: float | None = None
            if isinstance(offers, dict):
                price = _coerce_price(offers.get("price"))
            elif isinstance(offers, list) and offers:
                if isinstance(offers[0], dict):
                    price = _coerce_price(offers[0].get("price"))

            image = _coerce_image(node.get("image"))
            items.append(
                MenuItem(
                    name=name.strip(),
                    price=float(price) if price is not None else None,
                    category=str(category).strip() if category else None,
                    image_url=image,
                )
            )

    # de-dup by (name, price, category)
    seen: set[tuple[str, float | None, str | None]] = set()
    uniq: list[MenuItem] = []
    for it in items:
        key = (it.name.lower(), float(it.price) if it.price is not None else None, it.category.lower() if it.category else None)
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)

    return uniq


async def _fetch_html(client: httpx.AsyncClient, url: str) -> str | None:
    try:
        r = await client.get(url, follow_redirects=True)
        r.raise_for_status()
        ctype = r.headers.get("content-type", "")
        if "text/html" not in ctype and "application/xhtml" not in ctype:
            return None
        return r.text
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException:
        return None


async def _scrape_menu_and_rest_image(website_url: str) -> tuple[list[MenuItem], str | None]:
    timeout = httpx.Timeout(connect=6.0, read=12.0, write=12.0, pool=6.0)
    async with httpx.AsyncClient(timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}) as client:
        home_html = await _fetch_html(client, website_url)
        if not home_html:
            return [], None

        rest_img = _extract_og_image(website_url, home_html)

        links = _find_candidate_menu_links(website_url, home_html, limit=6)
        for url in links:
            html = await _fetch_html(client, url)
            if not html:
                continue
            # update rest img if still missing
            if not rest_img:
                rest_img = _extract_og_image(url, html)
            jsonlds = _extract_jsonld_blocks(html)
            for j in jsonlds:
                items = _extract_menu_items_from_jsonld(j)
                if len(items) >= 5:
                    if not rest_img:
                        # Fallback: use first dish image as restaurant image.
                        for it in items:
                            if it.image_url:
                                rest_img = urljoin(url, it.image_url)
                                break
                    return items, rest_img

        # 2) PDF menus (many restaurants publish menu as PDF)
        pdfs = _find_candidate_menu_pdfs(website_url, home_html, limit=3)
        for pdf_url in pdfs:
            b, ctype = await _fetch_bytes(client, pdf_url)
            if not b:
                continue
            if ctype and "pdf" not in ctype.lower() and not pdf_url.lower().endswith(".pdf"):
                continue
            items = _parse_pdf_menu(b)
            if len(items) >= 5:
                return items, rest_img

        return [], rest_img


def _extract_restaurant_details_from_jsonld(jsonld: Any) -> tuple[str | None, str | None]:
    """Extract (telephone, image_url) from JSON-LD blocks if present."""
    for node in _walk(jsonld):
        types = [t.lower() for t in _as_types(node.get("@type"))]
        if not types:
            continue
        if "restaurant" in types or "foodestablishment" in types:
            tel = node.get("telephone")
            if isinstance(tel, str) and tel.strip():
                tel = tel.strip()
            else:
                tel = None
            img = _coerce_image(node.get("image"))
            return tel, img
    return None, None


async def _scrape_menu_optional_from_website(
    website_url: str,
    *,
    min_items: int,
) -> tuple[list[MenuItem], str | None, str | None]:
    """Return (menu_items, restaurant_image_url, restaurant_phone).

    New relaxed mode:
    - We keep ALL restaurants from Places.
    - If a restaurant has dishes, we insert whatever is available.
    - Missing fields are allowed (price/image/category => NULL).
    - We still try to extract phone/image from JSON-LD + og:image.
    """

    timeout = httpx.Timeout(connect=6.0, read=12.0, write=12.0, pool=6.0)
    async with httpx.AsyncClient(timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}) as client:
        home_html = await _fetch_html(client, website_url)
        if not home_html:
            return [], None, None

        rest_img = _extract_og_image(website_url, home_html)
        rest_phone: str | None = None

        for j in _extract_jsonld_blocks(home_html):
            tel, img = _extract_restaurant_details_from_jsonld(j)
            if tel and not rest_phone:
                rest_phone = tel
            if img and not rest_img:
                rest_img = urljoin(website_url, img)

        links = _find_candidate_menu_links(website_url, home_html, limit=6)
        for url in links:
            html = await _fetch_html(client, url)
            if not html:
                continue

            if not rest_img:
                rest_img = _extract_og_image(url, html)

            for j in _extract_jsonld_blocks(html):
                tel, img = _extract_restaurant_details_from_jsonld(j)
                if tel and not rest_phone:
                    rest_phone = tel
                if img and not rest_img:
                    rest_img = urljoin(url, img)

                items = _extract_menu_items_from_jsonld(j)
                normalized: list[MenuItem] = []
                for it in items:
                    if not it.name:
                        continue
                    img_url = urljoin(url, it.image_url) if it.image_url else None
                    if isinstance(img_url, str) and img_url.lower().startswith("data:"):
                        img_url = None
                    normalized.append(
                        MenuItem(
                            name=it.name.strip(),
                            price=float(it.price) if it.price is not None else None,
                            category=it.category.strip() if isinstance(it.category, str) and it.category.strip() else None,
                            image_url=img_url,
                        )
                    )

                if len(normalized) >= int(min_items):
                    return normalized, rest_img, rest_phone

            # Fallback: parse visible text for lines like "Name ... 2500".
            text = _html_to_text(html)
            raw_items = _extract_items_from_text(text, require_currency=True)
            if not raw_items:
                # Second pass: some sites show prices without currency.
                # Filter aggressively to avoid addresses/contacts being parsed as dishes.
                raw_any = _extract_items_from_text(text, require_currency=False)
                bad_name_re = re.compile(
                    r"\b(ул\.|улица|пр\.|пр-т|проспект|мкр\.|микрорайон|жк|корпус|дом|кв\.|квартира|город|г\.)\b",
                    re.IGNORECASE,
                )
                raw_items = [
                    (n, p)
                    for (n, p) in raw_any
                    if 200.0 <= float(p) <= 50000.0
                    and not n.strip().endswith(",")
                    and not bad_name_re.search(n)
                ]

            if raw_items and len(raw_items) >= max(int(min_items), 6):
                return (
                    [MenuItem(name=n, price=float(p), category=None, image_url=None) for n, p in raw_items],
                    rest_img,
                    rest_phone,
                )

        # PDFs can still provide dish names/prices (images/categories usually missing)
        pdfs = _find_candidate_menu_pdfs(website_url, home_html, limit=3)
        for pdf_url in pdfs:
            b, ctype = await _fetch_bytes(client, pdf_url)
            if not b:
                continue
            if ctype and "pdf" not in ctype.lower() and not pdf_url.lower().endswith(".pdf"):
                continue
            items = _parse_pdf_menu(b)
            if len(items) >= int(min_items):
                return items, rest_img, rest_phone

        return [], rest_img, rest_phone


async def _scrape_required_menu_from_website(
    website_url: str,
    *,
    min_items: int,
) -> tuple[list[MenuItem], str | None, str | None]:
    """Return (menu_items, restaurant_image_url, restaurant_phone).

    We accept ONLY items that have required dish fields:
    - name
    - price
    - category (fallback to 'Основное')
    - image_url (must exist)

    We also try to extract a real restaurant image (og:image or Restaurant JSON-LD) and phone.
    """

    timeout = httpx.Timeout(connect=6.0, read=12.0, write=12.0, pool=6.0)
    async with httpx.AsyncClient(timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}) as client:
        home_html = await _fetch_html(client, website_url)
        if not home_html:
            return [], None, None

        rest_img = _extract_og_image(website_url, home_html)
        rest_phone: str | None = None

        # Try home JSON-LD too (often contains Restaurant schema)
        for j in _extract_jsonld_blocks(home_html):
            tel, img = _extract_restaurant_details_from_jsonld(j)
            if tel and not rest_phone:
                rest_phone = tel
            if img and not rest_img:
                rest_img = urljoin(website_url, img)

        links = _find_candidate_menu_links(website_url, home_html, limit=6)
        for url in links:
            html = await _fetch_html(client, url)
            if not html:
                continue

            if not rest_img:
                rest_img = _extract_og_image(url, html)

            jsonlds = _extract_jsonld_blocks(html)
            for j in jsonlds:
                tel, img = _extract_restaurant_details_from_jsonld(j)
                if tel and not rest_phone:
                    rest_phone = tel
                if img and not rest_img:
                    rest_img = urljoin(url, img)

                items = _extract_menu_items_from_jsonld(j)
                # Keep only dishes with required fields
                filtered: list[MenuItem] = []
                for it in items:
                    if not it.name or it.price is None:
                        continue
                    if not it.category:
                        continue
                    if not it.image_url:
                        continue
                    filtered.append(
                        MenuItem(
                            name=it.name,
                            price=float(it.price),
                            category=it.category or "Основное",
                            image_url=urljoin(url, it.image_url),
                        )
                    )

                if len(filtered) >= int(min_items):
                    return filtered, rest_img, rest_phone

        # PDFs usually don't contain dish images; they can't satisfy required dish.image_url.
        return [], rest_img, rest_phone


def _grid_centers(lat: float, lon: float, *, step_km: float, radius_km: float) -> list[tuple[float, float]]:
    if step_km <= 0 or radius_km <= 0:
        return [(lat, lon)]
    centers: list[tuple[float, float]] = []
    dlat = step_km / 111.0
    dlon = step_km / (111.0 * max(0.2, math.cos(math.radians(lat))))
    steps = int(radius_km / step_km)
    for i in range(-steps, steps + 1):
        for j in range(-steps, steps + 1):
            centers.append((lat + i * dlat, lon + j * dlon))
    return centers


async def _collect_shymkent_candidates(
    *,
    client: GooglePlacesClient,
    included_types: list[str] | None,
    places_mode: str,
    radius_m: int,
    max_pages: int,
    per_page: int,
    max_candidates: int,
    grid: bool,
    grid_step_km: float,
    grid_radius_km: float,
) -> list[PlacesRestaurant]:
    # Шымкент center
    lat, lon = (42.3417, 69.5901)

    # Wider coverage via grid.
    centers = _grid_centers(lat, lon, step_km=grid_step_km if grid else 0.0, radius_km=grid_radius_km if grid else 0.0)

    queries = [
        "рестораны Шымкент",
        "кафе Шымкент",
        "бар Шымкент",
        "кофейня Шымкент",
        "пицца Шымкент",
        "суши Шымкент",
    ]

    collected: list[PlacesRestaurant] = []

    for idx, (clat, clon) in enumerate(centers, start=1):
        location_bias = {
            "circle": {
                "center": {"latitude": float(clat), "longitude": float(clon)},
                "radius": float(radius_m),
            }
        }

        if places_mode == "nearby":
            types_to_query = included_types or ["restaurant"]
            for t in types_to_query:
                places = await client.search_nearby_all_pages(
                    latitude=float(clat),
                    longitude=float(clon),
                    radius_m=float(radius_m),
                    included_type=None,
                    included_types=[t],
                    max_pages=max_pages,
                    per_page=per_page,
                )
                collected.extend(places)
        else:
            for q in queries:
                places = await client.search_restaurants_all_pages(
                    q,
                    included_type=(included_types[0] if included_types else None),
                    location_bias=location_bias,
                    max_pages=max_pages,
                    per_page=per_page,
                )
                collected.extend(places)

        if idx == 1 or idx % 10 == 0:
            print(f"Places progress: center={idx}/{len(centers)} collected={len(collected)}")

        if max_candidates and len(collected) >= max_candidates:
            break

    # Unique by (name, address)
    uniq: list[PlacesRestaurant] = []
    seen: set[tuple[str, str]] = set()
    for p in collected:
        name = (p.name or "").strip()
        addr = (p.address or "").strip()
        if not name:
            continue
        key = (name.lower(), addr.lower())
        if key in seen:
            continue
        seen.add(key)
        uniq.append(p)
        if max_candidates and len(uniq) >= max_candidates:
            break

    return uniq


def _write_sql(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _common_header(title: str, now: str) -> str:
    return "\n".join(
        [
            f"-- {title}",
            "-- Source: Google Places + restaurant websites",
            f"-- UTC generated_at: {now}",
            "",
            'SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";',
            "START TRANSACTION;",
            'SET time_zone = "+00:00";',
            "/*!40101 SET NAMES utf8mb4 */;",
            "",
        ]
    )


async def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Stepwise pipeline (3 tables): 1) collect ALL Shymkent restaurants into `restaurants`, "
            "2) scrape dishes from websites when available (missing fields allowed => NULL) and insert into `dishes` + `restaurant_dishes`, "
            "3) write optional cleanup file (default is no-op; we keep all restaurants)."
        )
    )
    parser.add_argument("--dump", type=str, required=True, help="Path to existing phpMyAdmin dump .sql")
    parser.add_argument("--outdir", type=str, required=True, help="Output directory for step SQL files")

    parser.add_argument("--places-mode", choices=["text", "nearby"], default="nearby")
    parser.add_argument(
        "--included-type",
        type=str,
        default="restaurant",
        help="(legacy) Single Places type (e.g. restaurant). Prefer --included-types.",
    )
    parser.add_argument(
        "--included-types",
        type=str,
        default="restaurant,cafe,bar,meal_takeaway,meal_delivery",
        help="Comma-separated Places types to include (food/drink places).",
    )
    parser.add_argument("--radius-m", type=int, default=3500)
    parser.add_argument("--max-pages", type=int, default=3)
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--max-candidates", type=int, default=1200)

    parser.add_argument("--grid", action="store_true", help="Scan city using a grid of centers")
    parser.add_argument("--grid-step-km", type=float, default=5.5)
    parser.add_argument("--grid-radius-km", type=float, default=14.0)

    parser.add_argument("--min-menu-items", type=int, default=1)
    parser.add_argument(
        "--max-restaurants-with-menu",
        type=int,
        default=0,
        help="Limit accepted restaurants (0 = no limit)",
    )
    args = parser.parse_args()

    dump_path = Path(args.dump)
    dump_text = dump_path.read_text(encoding="utf-8", errors="replace")

    max_rest_id = _extract_max_id(dump_text, "restaurants", "id")
    max_dish_id = _extract_max_id(dump_text, "dishes", "id")
    max_rel_id = _extract_max_id(dump_text, "restaurant_dishes", "id")
    max_menu_img_id = _extract_max_id(dump_text, "restaurant_menu_images", "id")

    next_rest_id = max_rest_id + 1
    next_dish_id = max_dish_id + 1
    next_rel_id = max_rel_id + 1
    next_menu_img_id = max_menu_img_id + 1

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    included_types: list[str] | None
    raw_types = (args.included_types or "").strip()
    if raw_types.lower() in {"none", "null", ""}:
        included_types = None
    else:
        included_types = [t.strip() for t in raw_types.split(",") if t.strip()]
        if not included_types:
            # fallback to legacy flag
            legacy = (args.included_type or "").strip()
            included_types = [legacy] if legacy and legacy.lower() not in {"none", "null"} else None

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    # Step 0: (optional) table for menu images. Safe to ignore if you don't want photo links.
    step0_sql = (
        _common_header("STEP 0/3 (optional): create restaurant_menu_images table", now)
        + "-- Stores Places photo references (img_url = photo resource name).\n"
        + "-- OCR is local (no 3rd-party OCR API).\n\n"
        + "CREATE TABLE IF NOT EXISTS `restaurant_menu_images` (\n"
        + "  `id` int(11) NOT NULL AUTO_INCREMENT,\n"
        + "  `restaurant_id` int(11) NOT NULL,\n"
        + "  `img_url` varchar(2048) NOT NULL,\n"
        + "  `source` varchar(32) DEFAULT 'google_places',\n"
        + "  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),\n"
        + "  `ocr_text` longtext DEFAULT NULL,\n"
        + "  PRIMARY KEY (`id`),\n"
        + "  KEY `idx_restaurant_menu_images_restaurant_id` (`restaurant_id`)\n"
        + ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;\n"
        + "COMMIT;\n"
    )
    step0_path = outdir / "00_step0_create_restaurant_menu_images.sql"
    _write_sql(step0_path, step0_sql)
    print(f"Wrote: {step0_path}")

    # Step 1: collect ALL candidates in Shymkent
    client = GooglePlacesClient()
    print("Collecting Shymkent candidates from Places...")

    candidates_places = await _collect_shymkent_candidates(
        client=client,
        included_types=included_types,
        places_mode=args.places_mode,
        radius_m=int(args.radius_m),
        max_pages=int(args.max_pages),
        per_page=int(args.per_page),
        max_candidates=int(args.max_candidates),
        grid=bool(args.grid),
        grid_step_km=float(args.grid_step_km),
        grid_radius_km=float(args.grid_radius_km),
    )

    candidates: list[RestaurantCandidate] = []
    for p in candidates_places:
        candidates.append(RestaurantCandidate(id=next_rest_id, city="Шымкент", place=p))
        next_rest_id += 1

    step1_rows: list[str] = []
    for c in candidates:
        p = c.place
        rest_type = _guess_rest_type(getattr(p, "types", None)) or "Ресторан"
        step1_rows.append(
            "(" + ", ".join(
                [
                    str(c.id),
                    _sql_str(p.name),
                    _sql_str(p.address),
                    _sql_str(getattr(p, "phone", None)),
                    _sql_num(p.latitude),
                    _sql_num(p.longitude),
                    "NULL",
                    _sql_str(rest_type),
                    _sql_num(p.rating),
                ]
            ) + ")"
        )

    step1_sql = (
        _common_header("STEP 1/3: Shymkent — all restaurants (candidates from Places)", now)
        + "INSERT INTO `restaurants` (`id`,`name`,`address`,`phone`,`latitude`,`longitude`,`img_url`,`type`,`rating`) VALUES\n"
        + (",\n".join(step1_rows) if step1_rows else "-- no candidates")
        + (";\n" if step1_rows else "\n")
        + "COMMIT;\n"
    )

    step1_path = outdir / "01_step1_shymkent_all_restaurants_candidates.sql"
    _write_sql(step1_path, step1_sql)
    print(f"Wrote: {step1_path} rows={len(step1_rows)}")

    # Step 1b: menu image references from Google Places (optional)
    menu_img_rows: list[str] = []
    for c in candidates:
        for pn in (getattr(c.place, "photo_names", None) or [])[:3]:
            ref = _photo_media_ref(pn)
            if not ref:
                continue
            img_id = next_menu_img_id
            next_menu_img_id += 1
            menu_img_rows.append(
                f"({img_id}, {c.id}, {_sql_str(ref)}, 'google_places', {_sql_str(now)}, NULL)"
            )

    step1b_menu_imgs_sql = (
        _common_header(
            "STEP 1b/3 (optional): menu images from Places (INSERT restaurant_menu_images)",
            now,
        )
        + "-- img_url stores Places photo resource name; fetch bytes later via Places Photos media endpoint.\n"
        + "INSERT INTO `restaurant_menu_images` (`id`,`restaurant_id`,`img_url`,`source`,`created_at`,`ocr_text`) VALUES\n"
        + (",\n".join(menu_img_rows) if menu_img_rows else "-- no menu images")
        + (";\n" if menu_img_rows else "\n")
        + "COMMIT;\n"
    )
    step1b_menu_imgs_path = outdir / "06_step1b_insert_restaurant_menu_images.sql"
    _write_sql(step1b_menu_imgs_path, step1b_menu_imgs_sql)
    print(f"Wrote: {step1b_menu_imgs_path} menu_images={len(menu_img_rows)}")

    # Step 2: scrape dishes (if any). We always keep ALL restaurants.
    print("Scraping dishes from restaurant websites (optional)...")

    updates_sql: list[str] = []
    dishes_rows: list[str] = []
    rel_rows: list[str] = []

    restaurants_with_dishes: set[int] = set()
    attempted = 0
    with_website = 0

    for idx, c in enumerate(candidates, start=1):
        p = c.place
        website = getattr(p, "website", None)
        if not website:
            continue
        with_website += 1

        attempted += 1
        if attempted == 1 or attempted % 25 == 0:
            print(
                f"Scrape progress: candidates={idx}/{len(candidates)} with_website={with_website} attempted={attempted} restaurants_with_dishes={len(restaurants_with_dishes)}"
            )

        try:
            menu_items, rest_img, site_phone = await asyncio.wait_for(
                _scrape_menu_optional_from_website(website, min_items=int(args.min_menu_items or 0)),
                timeout=26.0,
            )
        except asyncio.TimeoutError:
            continue
        except (KeyboardInterrupt, SystemExit):
            raise
        except BaseException:
            continue

        # Restaurant updates (only fill missing fields; no extra columns).
        # phone
        if isinstance(site_phone, str) and site_phone.strip():
            updates_sql.append(
                f"UPDATE `restaurants` SET `phone`={_sql_str(site_phone.strip())} "
                f"WHERE `id`={c.id} AND (`phone` IS NULL OR `phone`='');"
            )
        # img_url
        if isinstance(rest_img, str) and rest_img.strip():
            updates_sql.append(
                f"UPDATE `restaurants` SET `img_url`={_sql_str(rest_img.strip())} "
                f"WHERE `id`={c.id} AND (`img_url` IS NULL OR `img_url`='');"
            )

        if not menu_items:
            continue

        restaurants_with_dishes.add(c.id)

        # Insert dishes + link (restaurant_dishes). Missing fields => NULL.
        for mi in menu_items:
            if not mi.name:
                continue

            dish_id = next_dish_id
            next_dish_id += 1

            dishes_rows.append(
                "(" + ", ".join(
                    [
                        str(dish_id),
                        _sql_str(mi.name.strip()),
                        _sql_num(round(float(mi.price), 2)) if mi.price is not None else "NULL",
                        _sql_str(mi.image_url.strip()) if isinstance(mi.image_url, str) and mi.image_url.strip() else "NULL",
                        _sql_str(mi.category.strip()) if isinstance(mi.category, str) and mi.category.strip() else "NULL",
                    ]
                ) + ")"
            )

            rel_id = next_rel_id
            next_rel_id += 1
            rel_rows.append(f"({rel_id}, {c.id}, {dish_id})")

        if args.max_restaurants_with_menu and len(restaurants_with_dishes) >= int(args.max_restaurants_with_menu):
            break

    step2_update_sql = (
        _common_header("STEP 2/3: Shymkent — fill restaurant fields when available (UPDATE restaurants)", now)
        + ("\n".join(updates_sql) + "\n" if updates_sql else "-- no updates\n")
        + "COMMIT;\n"
    )
    step2_update_path = outdir / "02_step2_update_restaurants_with_real_menu.sql"
    _write_sql(step2_update_path, step2_update_sql)
    print(f"Wrote: {step2_update_path} updates={len(updates_sql)}")

    step2_dishes_sql = (
        _common_header("STEP 2/3: Shymkent — dishes (INSERT dishes)", now)
        + "INSERT INTO `dishes` (`id`,`name`,`price`,`image_url`,`category`) VALUES\n"
        + (",\n".join(dishes_rows) if dishes_rows else "-- no dishes")
        + (";\n" if dishes_rows else "\n")
        + "COMMIT;\n"
    )
    step2_dishes_path = outdir / "03_step2_insert_dishes.sql"
    _write_sql(step2_dishes_path, step2_dishes_sql)
    print(f"Wrote: {step2_dishes_path} dishes={len(dishes_rows)}")

    step2_links_sql = (
        _common_header("STEP 2/3: Shymkent — restaurant↔dish links (INSERT restaurant_dishes)", now)
        + "INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES\n"
        + (",\n".join(rel_rows) if rel_rows else "-- no links")
        + (";\n" if rel_rows else "\n")
        + "COMMIT;\n"
    )
    step2_links_path = outdir / "04_step2_insert_restaurant_dishes.sql"
    _write_sql(step2_links_path, step2_links_sql)
    print(f"Wrote: {step2_links_path} links={len(rel_rows)}")

    # Step 3: optional cleanup (NO-OP by default; we keep all restaurants as requested)
    step3_cleanup_sql = (
        _common_header("STEP 3/3 (optional): cleanup (disabled by default)", now)
        + "-- This pipeline keeps ALL restaurants.\n"
        + "-- If you ever want to delete restaurants without dishes, generate DELETE statements here.\n"
        + "COMMIT;\n"
    )
    step3_cleanup_path = outdir / "05_step3_optional_cleanup_noop.sql"
    _write_sql(step3_cleanup_path, step3_cleanup_sql)
    print(f"Wrote: {step3_cleanup_path}")

    # Convenience: one combined SQL file for phpMyAdmin import.
    combined_sql = "\n\n".join(
        [
            step0_sql,
            step1_sql,
            step1b_menu_imgs_sql,
            step2_update_sql,
            step2_dishes_sql,
            step2_links_sql,
            step3_cleanup_sql,
        ]
    )
    combined_path = outdir / "99_all_steps_combined.sql"
    _write_sql(combined_path, combined_sql)
    print(f"Wrote: {combined_path}")

    print("Done")
    print(f"Restaurants (all): {len(candidates)}")
    print(f"Restaurants w/ dishes: {len(restaurants_with_dishes)}")


if __name__ == "__main__":
    asyncio.run(main())
