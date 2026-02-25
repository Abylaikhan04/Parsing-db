from __future__ import annotations

import argparse
import csv
import json
import html as html_stdlib
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False

try:
    from requests_html import HTMLSession
    REQUESTS_HTML_AVAILABLE = True
except ImportError:
    REQUESTS_HTML_AVAILABLE = False

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False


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


def _common_header(title: str, now: str) -> str:
    return "\n".join(
        [
            f"-- {title}",
            "-- Source: delivery platforms (public pages / provided URLs)",
            f"-- UTC generated_at: {now}",
            "",
            'SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";',
            "START TRANSACTION;",
            'SET time_zone = "+00:00";',
            "/*!40101 SET NAMES utf8mb4 */;",
            "",
        ]
    )


def _detect_dishes_schema_is_full(dump_text: str) -> bool:
    # Heuristic: if the schema mentions `ingredients` column, we assume full schema.
    m = re.search(r"CREATE TABLE\s+`dishes`\s*\(.*?\)\s*ENGINE=", dump_text, flags=re.I | re.S)
    if not m:
        # Fall back to checking inserts; if they reference category+cuisines+ingredients, it's full.
        return "`ingredients`" in dump_text and "INSERT INTO `dishes`" in dump_text
    block = m.group(0)
    return "`ingredients`" in block


def _parse_price(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        try:
            return float(value)
        except Exception:
            return None
    if isinstance(value, str):
        s = value.strip()
        # Normalize "2 500" -> "2500"
        s = s.replace("\u00a0", " ")
        s = re.sub(r"\s+", " ", s)
        s2 = re.sub(r"[^0-9.,]", "", s)
        if not s2:
            return None
        # Prefer dot as decimal separator
        if s2.count(",") == 1 and s2.count(".") == 0:
            s2 = s2.replace(",", ".")
        s2 = s2.replace(",", "")
        try:
            return float(s2)
        except Exception:
            return None
    return None


def _extract_json_from_next_data(html: str) -> Any | None:
    # Next.js
    m = re.search(r"<script[^>]+id=\"__NEXT_DATA__\"[^>]*>(.*?)</script>", html, flags=re.I | re.S)
    if not m:
        return None
    raw = m.group(1).strip()
    try:
        return json.loads(raw)
    except Exception:
        return None


def _extract_jsonld(html: str) -> list[Any]:
    out: list[Any] = []
    for m in re.finditer(r"<script[^>]+type=\"application/ld\+json\"[^>]*>(.*?)</script>", html, flags=re.I | re.S):
        raw = m.group(1).strip()
        if not raw:
            continue
        try:
            out.append(json.loads(raw))
        except Exception:
            continue
    return out


def _extract_application_json_scripts(html: str) -> list[Any]:
    """Extract JSON blobs from <script type="application/json"> tags.

    Some modern sites (including Wolt) embed client-side state and chunk manifests
    using this tag type. Menu data might be present there.
    """

    out: list[Any] = []
    for m in re.finditer(r"<script[^>]+type=\"application/json\"[^>]*>(.*?)</script>", html, flags=re.I | re.S):
        raw = m.group(1).strip()
        if not raw:
            continue
        # Guard against huge non-JSON or HTML-escaped content
        if raw.startswith("<!--"):
            continue
        raw = html_stdlib.unescape(raw)
        try:
            out.append(json.loads(raw))
        except Exception:
            continue
    return out


def _deep_iter(obj: Any):
    stack = [obj]
    while stack:
        cur = stack.pop()
        yield cur
        if isinstance(cur, dict):
            for v in cur.values():
                stack.append(v)
        elif isinstance(cur, list):
            for v in cur:
                stack.append(v)


def _guess_items_from_json(data: Any) -> list[MenuItem]:
    items: list[MenuItem] = []

    # First try: structured categories/sections
    def scan_sections(node: Any) -> None:
        if not isinstance(node, dict):
            return
        for key in ("categories", "sections", "menuSections", "menu_sections"):
            sec = node.get(key)
            if isinstance(sec, list):
                for s in sec:
                    if not isinstance(s, dict):
                        continue
                    cat = s.get("name") or s.get("title") or s.get("category")
                    # common item keys
                    for items_key in ("items", "products", "menuItems", "menu_items"):
                        arr = s.get(items_key)
                        if isinstance(arr, list):
                            for it in arr:
                                mi = _item_from_dict(it, cat)
                                if mi:
                                    items.append(mi)

    def _item_from_dict(d: Any, cat: str | None) -> MenuItem | None:
        if not isinstance(d, dict):
            return None
        name = d.get("name") or d.get("title") or d.get("productName")
        if not isinstance(name, str) or not name.strip():
            return None

        price = (
            d.get("price")
            or d.get("priceAmount")
            or d.get("basePrice")
            or (d.get("offer") or {}).get("price") if isinstance(d.get("offer"), dict) else None
        )
        p = _parse_price(price)

        img = d.get("image") or d.get("imageUrl") or d.get("image_url")
        if isinstance(img, list) and img:
            img = img[0]
        img_url = img if isinstance(img, str) and img.strip() else None

        category = cat
        if not category:
            category = d.get("category") or d.get("categoryName")
        if isinstance(category, str):
            category = category.strip() or None
        else:
            category = None

        return MenuItem(name=name.strip(), price=p, category=category, image_url=img_url)

    # Scan obvious section structures
    for cur in _deep_iter(data):
        scan_sections(cur)

    if items:
        return _dedupe_items(items)

    # Fallback: heuristic object match
    for cur in _deep_iter(data):
        if not isinstance(cur, dict):
            continue
        mi = None
        if "name" in cur and ("price" in cur or "priceAmount" in cur or "basePrice" in cur):
            mi = _item_from_dict(cur, None)
        if mi:
            items.append(mi)

    return _dedupe_items(items)


def _dedupe_items(items: list[MenuItem]) -> list[MenuItem]:
    seen: set[tuple[str, float | None, str | None]] = set()
    out: list[MenuItem] = []
    for it in items:
        key = (it.name.lower(), it.price, (it.category or "").lower() or None)
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def _fetch_html(url: str, timeout_s: float = 30.0) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    with httpx.Client(follow_redirects=True, timeout=timeout_s, headers=headers) as client:
        r = client.get(url)
        r.raise_for_status()
        return r.text


def _is_valid_dish_name(name: str, price: float | None) -> bool:
    """Filter out junk items that are not real dishes."""
    if not name or len(name) < 3:
        return False
    
    name_lower = name.lower().strip()
    
    # Filter out UI elements and junk
    junk_patterns = [
        r'^открыть',
        r'^закрыть',
        r'^\d+\s*(kzt|₸|тг|kzt)',  # Price labels
        r'^\d{1,3}[\s,]\d{3}\s*(kzt|₸)?$',  # "3 075 KZT" or "3 075"
        r'^[\d\s,.]+$',  # Only numbers/spaces
        r'^[x×]\d+',  # Quantity multipliers
        r'^\d+\s*min',
        r'доставк',
        r'самовывоз',
        r'популярн',
        r'категори',
        r'добавить',
        r'^меню$',
        r'^акции$',
        r'^новинк',
    ]
    
    for pattern in junk_patterns:
        if re.search(pattern, name_lower):
            return False
    
    # Filter unrealistic prices
    if price is not None:
        if price < 100 or price > 50000:  # Realistic dish price range in KZT
            return False
    
    # Restaurant names (often extracted as items)
    if any(word in name_lower for word in ['restaurant', 'ресторан', 'wolt', 'доставка', 'cafe', 'кафе']):
        return False
    
    return True


def _deep_search_wolt_menu_in_html(html: str) -> list[MenuItem]:
    """Deep search for Wolt menu data in HTML without JS rendering.
    
    Looks for menu data in:
    - All <script> tags containing JSON
    - data-* attributes
    - HTML structure patterns
    """
    if not BS4_AVAILABLE:
        return []
    
    soup = BeautifulSoup(html, 'html.parser')
    items: list[MenuItem] = []
    seen: set[tuple[str, float | None]] = set()
    
    # Strategy 1: Find all <script> tags and try to parse as JSON
    for script in soup.find_all('script'):
        text = script.string or ""
        if len(text) < 100:
            continue
        
        # Try to find JSON objects in script content
        # Look for patterns like: "items":[{...}] or "menu":[{...}]
        for match in re.finditer(r'[\[{][\s\S]{50,50000}?[\]}]', text):
            try:
                data = json.loads(match.group(0))
                found = _guess_items_from_json(data)
                for item in found:
                    if not _is_valid_dish_name(item.name, item.price):
                        continue
                    key = (item.name.lower(), item.price)
                    if key not in seen:
                        seen.add(key)
                        items.append(item)
            except:
                continue
        
        if items:
            break
    
    # Strategy 2: Look for specific Wolt patterns in text content
    if not items:
        # Extract all text and look for price patterns
        all_text = soup.get_text(separator='\n')
        lines = [l.strip() for l in all_text.split('\n') if l.strip()]
        
        for i in range(len(lines) - 1):
            line = lines[i]
            # Skip lines that are too short or too long
            if len(line) < 3 or len(line) > 150:
                continue
            
            # Look for price in next 3 lines
            for j in range(i + 1, min(i + 4, len(lines))):
                price = _parse_price(lines[j])
                if price and price > 0:
                    # This looks like: dish name on one line, price on next line
                    if not _is_valid_dish_name(line, price):
                        break
                    key = (line.lower(), price)
                    if key not in seen and len(line) > 2:
                        seen.add(key)
                        items.append(MenuItem(name=line, price=price, category=None, image_url=None))
                        break
    
    return items


def _scrape_wolt_with_requests_html(url: str, timeout_s: float = 30.0) -> list[MenuItem]:
    """Scrape Wolt menu using requests-html (lightweight JS rendering)."""
    if not REQUESTS_HTML_AVAILABLE:
        raise RuntimeError("requests-html not installed; run: pip install requests-html")

    session = HTMLSession()
    try:
        r = session.get(url, timeout=timeout_s)
        # Render JavaScript
        r.html.render(timeout=timeout_s, sleep=3)
        
        items: list[MenuItem] = []
        seen: set[tuple[str, float | None]] = set()
        
        # Extract text from rendered page
        text = r.html.text
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        
        # Look for name + price patterns
        for i, line in enumerate(lines):
            if len(line) < 3 or len(line) > 150:
                continue
            
            # Check if next line contains a price
            if i + 1 < len(lines):
                price = _parse_price(lines[i + 1])
                if price is not None and len(line) > 2:
                    key = (line.lower(), price)
                    if key not in seen:
                        seen.add(key)
                        items.append(MenuItem(name=line, price=price, category=None, image_url=None))
        
        return items
    finally:
        session.close()


def _scrape_wolt_with_selenium(url: str, timeout_s: float = 30.0) -> list[MenuItem]:
    """Scrape Wolt menu using Selenium headless Chrome (JS rendering required)."""
    if not SELENIUM_AVAILABLE:
        raise RuntimeError("selenium not installed; run: pip install selenium webdriver-manager")

    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    chrome_options.add_argument("--lang=ru-RU")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.get(url)
        # Wait for menu items to appear (look for elements with price/name patterns)
        # Wolt typically uses data-test-id or specific class names for menu items
        time.sleep(5)  # Give JS time to render

        # Strategy 1: Look for elements that contain both dish name and price
        items: list[MenuItem] = []
        seen: set[tuple[str, float | None]] = set()

        # Try to find menu item containers (common Wolt selectors)
        selectors = [
            "[data-test-id*='menu-item']",
            "[data-test-id*='MenuItem']",
            "[data-test-id*='horizontal-item-card']",
            "div[class*='MenuItem']",
            "div[class*='menu-item']",
            "div[class*='HorizontalItemCard']",
        ]

        for selector in selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    print(f"  Found {len(elements)} elements with selector: {selector}", file=sys.stderr)
                    for elem in elements:
                        try:
                            text = elem.text.strip()
                            if not text or len(text) < 3:
                                continue

                            # Parse text looking for name + price pattern
                            lines = [line.strip() for line in text.split("\n") if line.strip()]
                            if not lines:
                                continue

                            name = lines[0]
                            price = None
                            category = None

                            # Look for price in subsequent lines
                            for line in lines[1:]:
                                p = _parse_price(line)
                                if p is not None:
                                    price = p
                                    break

                            if name and len(name) > 2:
                                key = (name.lower(), price)
                                if key not in seen:
                                    seen.add(key)
                                    items.append(MenuItem(name=name, price=price, category=category, image_url=None))
                        except Exception:
                            continue
                    if items:
                        break  # Found items with this selector, no need to try others
            except Exception:
                continue

        # Strategy 2: If no structured items found, parse visible page text
        if not items:
            body_text = driver.find_element(By.TAG_NAME, "body").text
            lines = [line.strip() for line in body_text.split("\n") if line.strip()]
            for i, line in enumerate(lines):
                # Look for lines that might be dish names followed by price
                if len(line) < 3 or len(line) > 150:
                    continue
                # Check next few lines for price
                price = None
                for j in range(i + 1, min(i + 4, len(lines))):
                    p = _parse_price(lines[j])
                    if p is not None:
                        price = p
                        break
                if price is not None:
                    key = (line.lower(), price)
                    if key not in seen:
                        seen.add(key)
                        items.append(MenuItem(name=line, price=price, category=None, image_url=None))

        return items

    finally:
        driver.quit()


def _scrape_yandex_eda_menu(url: str) -> list[MenuItem]:
    """
    Scrape Yandex.Eda restaurant menu from URL.
    Yandex.Eda embeds menu data in HTML as JSON.
    
    Returns:
        list[MenuItem]: list of menu items
    """
    items: list[MenuItem] = []
    seen: set[tuple[str, float | None]] = set()
    
    try:
        print(f"  Trying to scrape Yandex.Eda: {url}...", file=sys.stderr)
        html = _fetch_html(url)
        
        if not BS4_AVAILABLE:
            print(f"  ERROR: BeautifulSoup not available", file=sys.stderr)
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # Strategy 1: Look for JSON data in <script> tags
        for script in soup.find_all('script'):
            script_text = script.string
            if not script_text:
                continue
            
            # Yandex.Eda often has large JSON blobs with restaurant data
            # Look for patterns like: "menu":[...], "items":[...], "products":[...]
            if 'menu' in script_text.lower() or 'items' in script_text.lower() or 'product' in script_text.lower():
                # Try to extract JSON
                for match in re.finditer(r'[\[{][\s\S]{100,150000}?[\]}]', script_text):
                    json_text = match.group(0)
                    try:
                        data = json.loads(json_text)
                        # Look for menu items in the JSON
                        found_items = _extract_yandex_menu_items(data)
                        for item in found_items:
                            name = item.get('name', '').strip()
                            price = _parse_price(str(item.get('price', 0)))
                            
                            if name and _is_valid_dish_name(name, price):
                                key = (name.lower(), price)
                                if key not in seen:
                                    seen.add(key)
                                    items.append(MenuItem(
                                        name=name,
                                        price=price,
                                        category=item.get('category'),
                                        image_url=item.get('image_url')
                                    ))
                    except:
                        continue
        
        # Strategy 2: Look in HTML structure for visible menu items
        if not items:
            # Yandex.Eda uses various CSS classes for menu items
            # Try common patterns
            for elem in soup.find_all(['div', 'li', 'article'], class_=re.compile(r'(item|product|dish|menu)', re.I)):
                # Find name
                name_elem = elem.find(['h3', 'h4', 'span', 'div'], class_=re.compile(r'(name|title)', re.I))
                # Find price
                price_elem = elem.find(['span', 'div', 'p'], class_=re.compile(r'(price|cost)', re.I))
                
                if name_elem and price_elem:
                    name = name_elem.get_text(strip=True)
                    price = _parse_price(price_elem.get_text(strip=True))
                    
                    if name and _is_valid_dish_name(name, price):
                        key = (name.lower(), price)
                        if key not in seen:
                            seen.add(key)
                            items.append(MenuItem(name=name, price=price, category=None, image_url=None))
        
        if items:
            print(f"  ✓ Found {len(items)} items from Yandex.Eda", file=sys.stderr)
        else:
            print(f"  ⚠️  No items found on Yandex.Eda page", file=sys.stderr)
        
        return items
        
    except Exception as e:
        print(f"  ERROR scraping Yandex.Eda: {e}", file=sys.stderr)
        return []


def _extract_yandex_menu_items(obj: Any, items: list[dict] | None = None) -> list[dict]:
    """
    Recursively extract menu items from Yandex.Eda JSON structure.
    
    Returns:
        list[dict]: items with keys: name, price, category, image_url
    """
    if items is None:
        items = []
    
    if isinstance(obj, dict):
        # Check if this looks like a menu item
        if _looks_like_menu_item_yandex(obj):
            item = {
                'name': obj.get('name', obj.get('title', obj.get('text', ''))),
                'price': obj.get('price', obj.get('cost', obj.get('priceV2', 0))),
                'category': obj.get('category', obj.get('categoryName', '')),
                'image_url': obj.get('image', obj.get('picture', obj.get('imageUrl', '')))
            }
            if item['name']:
                items.append(item)
        
        # Recurse into nested objects
        for value in obj.values():
            _extract_yandex_menu_items(value, items)
    
    elif isinstance(obj, list):
        for item in obj:
            _extract_yandex_menu_items(item, items)
    
    return items


def _looks_like_menu_item_yandex(obj: dict) -> bool:
    """
    Check if a dict looks like a Yandex.Eda menu item.
    """
    if not isinstance(obj, dict):
        return False
    
    # Must have name or title
    has_name = any(k in obj for k in ['name', 'title', 'text'])
    # Must have price
    has_price = any(k in obj for k in ['price', 'cost', 'priceV2'])
    # Should have reasonable structure
    has_reasonable_keys = 2 <= len(obj) <= 20
    
    return has_name and has_price and has_reasonable_keys


def _scrape_menu_from_url(platform: str, url: str) -> list[MenuItem]:
    # Yandex.Eda handling
    if platform.lower() == "yandex" and "eda.yandex" in url.lower():
        return _scrape_yandex_eda_menu(url)
    
    # Wolt requires special handling
    if platform.lower() == "wolt" and "wolt.com" in url.lower():
        # Strategy 1: Try deep HTML search first (no JS needed, fast)
        try:
            print(f"  Trying deep HTML search for {url}...", file=sys.stderr)
            html = _fetch_html(url)
            items = _deep_search_wolt_menu_in_html(html)
            if items:
                print(f"  ✓ Found {len(items)} items with deep HTML search", file=sys.stderr)
                return items
            else:
                print(f"  No items in HTML, need JS rendering", file=sys.stderr)
        except Exception as e:
            print(f"  Deep HTML search failed: {e}", file=sys.stderr)
        
        # Strategy 2: Try requests-html (JS rendering, heavier)
        if REQUESTS_HTML_AVAILABLE:
            try:
                print(f"  Trying requests-html for {url}...", file=sys.stderr)
                items = _scrape_wolt_with_requests_html(url)
                if items:
                    print(f"  ✓ Found {len(items)} items with requests-html", file=sys.stderr)
                    return items
            except Exception as e:
                print(f"  requests-html failed: {e}", file=sys.stderr)
        
        # Strategy 3: Try selenium (most reliable but slowest)
        if SELENIUM_AVAILABLE:
            try:
                print(f"  Trying selenium for {url}...", file=sys.stderr)
                return _scrape_wolt_with_selenium(url)
            except Exception as e:
                print(f"  selenium failed: {e}", file=sys.stderr)
                return []
        else:
            print(f"  ERROR: Wolt requires JS rendering but neither requests-html nor selenium available", file=sys.stderr)
            return []

    # For other platforms: try simple HTTP scraping
    # If a platform requires login/app geolocation JS-only API, this will likely return 0 items.
    html = _fetch_html(url)

    data = _extract_json_from_next_data(html)
    if data is not None:
        items = _guess_items_from_json(data)
        if items:
            return items

    for j in _extract_jsonld(html):
        items = _guess_items_from_json(j)
        if items:
            return items

    for j in _extract_application_json_scripts(html):
        items = _guess_items_from_json(j)
        if items:
            return items

    # No luck
    return []


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Generate MySQL INSERTs into `dishes` + `restaurant_dishes` from delivery platform menu pages. "
            "Input is a CSV mapping restaurant_id -> platform -> url."
        )
    )
    parser.add_argument("--dump", type=str, required=True, help="Path to existing phpMyAdmin dump .sql")
    parser.add_argument("--links-csv", type=str, required=True, help="CSV with restaurant_id, platform, url")
    parser.add_argument("--out", type=str, required=True, help="Output .sql file")
    parser.add_argument("--only-status", type=str, default="", help="If set, process only rows with status=VALUE")
    parser.add_argument("--max-restaurants", type=int, default=0, help="Limit processed restaurants (0 = no limit)")
    parser.add_argument("--max-items-per-restaurant", type=int, default=0, help="Limit menu items per restaurant")

    args = parser.parse_args()

    dump_text = Path(args.dump).read_text(encoding="utf-8", errors="replace")

    max_dish_id = _extract_max_id(dump_text, "dishes", "id")
    max_rel_id = _extract_max_id(dump_text, "restaurant_dishes", "id")

    next_dish_id = max_dish_id + 1
    next_rel_id = max_rel_id + 1

    full_schema = _detect_dishes_schema_is_full(dump_text)

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    dishes_rows: list[str] = []
    rel_rows: list[str] = []

    processed = 0

    with Path(args.links_csv).open("r", encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            rid_raw = (row.get("restaurant_id") or "").strip()
            platform = (row.get("platform") or "").strip().lower() or "other"
            url = (row.get("url") or "").strip()
            status = (row.get("status") or "").strip()

            if not rid_raw or not url:
                continue

            if args.only_status and status != args.only_status:
                continue

            try:
                restaurant_id = int(rid_raw)
            except ValueError:
                continue

            try:
                items = _scrape_menu_from_url(platform, url)
            except Exception as e:
                print(f"WARN: restaurant_id={restaurant_id} platform={platform} url={url} error={e}", file=sys.stderr)
                continue

            if not items:
                print(f"INFO: no items found restaurant_id={restaurant_id} platform={platform}")
                continue

            if args.max_items_per_restaurant and len(items) > int(args.max_items_per_restaurant):
                items = items[: int(args.max_items_per_restaurant)]

            for it in items:
                dish_id = next_dish_id
                next_dish_id += 1

                if full_schema:
                    dishes_rows.append(
                        "(" + ", ".join(
                            [
                                str(dish_id),
                                _sql_str(it.name),
                                _sql_str(it.category) if it.category else "NULL",
                                "NULL",  # cuisines
                                _sql_num(round(float(it.price), 2)) if it.price is not None else "NULL",
                                "NULL",  # ingredients
                                _sql_str(it.image_url) if it.image_url else "NULL",
                                "CURRENT_TIMESTAMP()",
                            ]
                        ) + ")"
                    )
                else:
                    dishes_rows.append(
                        "(" + ", ".join(
                            [
                                str(dish_id),
                                _sql_str(it.name),
                                _sql_num(round(float(it.price), 2)) if it.price is not None else "NULL",
                                _sql_str(it.image_url) if it.image_url else "NULL",
                                _sql_str(it.category) if it.category else "NULL",
                            ]
                        ) + ")"
                    )

                rel_id = next_rel_id
                next_rel_id += 1
                rel_rows.append(f"({rel_id}, {restaurant_id}, {dish_id})")

            processed += 1
            print(f"OK: restaurant_id={restaurant_id} items={len(items)}")

            if args.max_restaurants and processed >= int(args.max_restaurants):
                break

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    chunks: list[str] = []

    if full_schema:
        chunks.append(
            _common_header("STEP X: delivery menus (INSERT dishes)", now)
            + "INSERT INTO `dishes` (`id`,`name`,`category`,`cuisines`,`price`,`ingredients`,`image_url`,`created_at`) VALUES\n"
            + (",\n".join(dishes_rows) if dishes_rows else "-- no dishes")
            + (";\n" if dishes_rows else "\n")
            + "COMMIT;\n"
        )
    else:
        chunks.append(
            _common_header("STEP X: delivery menus (INSERT dishes)", now)
            + "INSERT INTO `dishes` (`id`,`name`,`price`,`image_url`,`category`) VALUES\n"
            + (",\n".join(dishes_rows) if dishes_rows else "-- no dishes")
            + (";\n" if dishes_rows else "\n")
            + "COMMIT;\n"
        )

    chunks.append(
        "\n\n"
        + _common_header("STEP X: delivery menus (INSERT restaurant_dishes)", now)
        + "INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES\n"
        + (",\n".join(rel_rows) if rel_rows else "-- no links")
        + (";\n" if rel_rows else "\n")
        + "COMMIT;\n"
    )

    out_path.write_text("".join(chunks), encoding="utf-8")
    print(f"Wrote: {out_path}")
    print(f"Restaurants processed: {processed}")
    print(f"Dishes inserted: {len(dishes_rows)}")


if __name__ == "__main__":
    main()
