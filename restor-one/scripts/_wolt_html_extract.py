"""
Extract menu items directly from Wolt restaurant HTML page by parsing visible text/structure.
"""
import json
import re
import sys

import httpx
from bs4 import BeautifulSoup


def fetch_html(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    with httpx.Client(follow_redirects=True, timeout=30.0, headers=headers) as client:
        r = client.get(url)
        r.raise_for_status()
        return r.text


def extract_menu_from_wolt_html(html: str) -> list[dict]:
    """Try to extract menu items from Wolt page HTML using heuristics."""
    soup = BeautifulSoup(html, "html.parser")
    items = []

    # Strategy 1: Look for JSON-LD with hasMenu / hasMenuItem
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except Exception:
            continue
        # Recursively search for menu-like structures
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                # Check if it looks like a menu item
                if "name" in cur and ("price" in cur or "offers" in cur):
                    name = cur.get("name")
                    price = cur.get("price")
                    if not price and isinstance(cur.get("offers"), dict):
                        price = cur.get("offers", {}).get("price")
                    if name:
                        items.append({"name": name, "price": price, "source": "jsonld"})
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)

    # Strategy 2: Look for <script> tags containing "venue" or "menu" data structures
    for script in soup.find_all("script"):
        text = script.string or ""
        if len(text) < 50 or len(text) > 5_000_000:
            continue
        # Try to find JSON-like blocks in the script
        for match in re.finditer(r"\{[^{}]{20,10000}\}", text):
            try:
                snippet = match.group(0)
                obj = json.loads(snippet)
            except Exception:
                continue
            # Look for objects with name+price pairs
            if isinstance(obj, dict) and "name" in obj and ("price" in obj or "priceAmount" in obj):
                name = obj.get("name")
                price = obj.get("price") or obj.get("priceAmount")
                if name and price:
                    items.append({"name": name, "price": price, "source": "script_snippet"})

    # Strategy 3: Parse visible DOM text looking for patterns like "ItemName 1500₸"
    # (This is fragile and may produce false positives)
    body_text = soup.get_text(separator="\n")
    lines = [line.strip() for line in body_text.split("\n") if line.strip()]
    # Look for lines ending with price-like patterns
    for line in lines:
        # Match e.g. "Лагман 1500 ₸" or "Pizza 12.50"
        m = re.search(r"^(.+?)\s+([\d\s,.]+)\s*[₸₽$€]?\s*$", line)
        if m:
            item_name = m.group(1).strip()
            price_str = m.group(2).strip()
            # Basic filtering: names should be reasonable length, not just numbers
            if 3 < len(item_name) < 100 and not item_name.replace(" ", "").isdigit():
                items.append({"name": item_name, "price": price_str, "source": "dom_text_pattern"})

    return items


def main():
    if len(sys.argv) < 2:
        print("Usage: py _wolt_html_extract.py <wolt_url>")
        sys.exit(1)

    url = sys.argv[1]
    print(f"Fetching: {url}")
    html = fetch_html(url)
    print(f"HTML length: {len(html)}")

    items = extract_menu_from_wolt_html(html)
    print(f"\nExtracted {len(items)} potential menu items:")
    for i, it in enumerate(items[:50], 1):
        print(f"{i:3d}. {it['name'][:60]:60s} | {str(it['price'])[:20]:20s} | {it['source']}")

    if len(items) > 50:
        print(f"... and {len(items) - 50} more items")


if __name__ == "__main__":
    main()
