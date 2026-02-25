import json
import re
import html as html_stdlib
from urllib.parse import urlparse

import httpx

URLS = [
    "https://wolt.com/ru/kaz/almaty/restaurant/as-qazan-zhandosov",
    "https://wolt.com/ru/kaz/almaty/restaurant/tabuko1",
]


def slug_from_url(url: str) -> str:
    path = urlparse(url).path.rstrip("/")
    return path.split("/")[-1]


def try_get_json(url: str, *, show_404: bool = False, referer: str | None = None) -> bool:
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if referer:
        headers["Referer"] = referer
        headers["Origin"] = "https://wolt.com"
    with httpx.Client(follow_redirects=True, timeout=30.0, headers=headers) as client:
        r = client.get(url)
        ctype = (r.headers.get("content-type") or "").lower()

        if r.status_code == 404 and not show_404 and "json" not in ctype:
            return False

        print("GET", url)
        print(" status", r.status_code)
        print(" content-type", r.headers.get("content-type"))
        if r.status_code >= 400:
            print(r.text[:200])
            return True
        try:
            data = r.json()
        except Exception:
            print(" not JSON; head:", r.text[:200])
            return True
        # Print a shallow key summary
        if isinstance(data, dict):
            print(" keys", list(data.keys())[:40])
        elif isinstance(data, list):
            print(" list_len", len(data))
        print(" json_size", len(json.dumps(data)))
        return True


def main() -> None:
    for page in URLS:
        slug = slug_from_url(page)
        print("\n=== PAGE HTML INSPECTION:", page, "===")

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        }
        with httpx.Client(follow_redirects=True, timeout=30.0, headers=headers) as client:
            html = client.get(page).text
        print(" html_len", len(html))
        low = html.lower()
        print(" script_type_application_json", low.count('type="application/json"'))
        print(" script_type_jsonld", low.count('type="application/ld+json"'))
        print(" has_next_data_id", '__next_data__' in low)

        # Inspect application/json script blobs (if any)
        blobs = re.findall(r'<script[^>]+type="application/json"[^>]*>(.*?)</script>', html, flags=re.I | re.S)
        print(" app_json_blobs", len(blobs))
        for idx, raw in enumerate(blobs[:6]):
            raw = html_stdlib.unescape(raw.strip())
            print("  blob", idx, "len", len(raw))
            try:
                data = json.loads(raw)
            except Exception:
                print("   not_json_head", raw[:220].replace("\n", " ").replace("\r", " "))
                continue
            if isinstance(data, dict):
                print("   dict_keys", list(data.keys())[:40])
            elif isinstance(data, list):
                print("   list_len", len(data))
            else:
                print("   type", type(data).__name__)
        # Quick hints about embedded endpoints / state containers
        for needle in (
            "graphql",
            "api",
            "__NEXT_DATA__",
            "__APOLLO_STATE__",
            "__NUXT__",
            "__INITIAL_STATE__",
            "__PRELOADED_STATE__",
            "menu",
            "venue",
            "consumer",
            "page-data",
        ):
            print(" contains", needle, needle in html)

        state_markers = sorted(set(re.findall(r"__([A-Z0-9_]{3,60})__", html)))
        if state_markers:
            print(" state_markers", state_markers[:80])

        # Try to locate API-like endpoints in the HTML
        api_like = set()
        api_like.update(re.findall(r"https?://[^\s'\"]*api\.wolt\.com[^\s'\"]*", html, flags=re.I))
        api_like.update(re.findall(r"https?://[^\s'\"]*restaurant-api[^\s'\"]*", html, flags=re.I))
        api_like.update(re.findall(r"https?://[^\s'\"]*consumer-api[^\s'\"]*", html, flags=re.I))
        api_like.update(re.findall(r"/api/[^\s'\"]+", html, flags=re.I))
        api_like.update(re.findall(r"/v\d+/[^\s'\"]+", html, flags=re.I))

        if api_like:
            print(" api_like_sample", len(api_like))
            for u in sorted(api_like)[:80]:
                print("  ", u)

        # Try to locate venue IDs or other identifiers in raw HTML
        hex24 = re.findall(r"\b[0-9a-f]{24}\b", html, flags=re.I)
        if hex24:
            uniq = sorted(set(h.lower() for h in hex24))
            print(" hex24_count", len(hex24), "unique", len(uniq))
            for h in uniq[:20]:
                print("  hex24", h)

        for pat in (
            r"venueId\"\s*:\s*\"([^\"]+)\"",
            r"venue_id\"\s*:\s*\"([^\"]+)\"",
            r"\"venue\"\s*:\s*\{[^}]*\"id\"\s*:\s*\"([^\"]+)\"",
            r"\"venue\"\s*:\s*\{[^}]*\"publicId\"\s*:\s*\"([^\"]+)\"",
        ):
            m2 = re.search(pat, html, flags=re.I | re.S)
            if m2:
                print(" id_match", pat, "->", m2.group(1)[:80])
        # Print some URL-like strings
        urls = set(re.findall(r"https?://[^\s'\"]+", html))
        if urls:
            sample = sorted(urls)[:30]
            print(" url_sample", len(urls))
            for u in sample:
                print("  ", u)
        # Extract __NEXT_DATA__ if present
        m = re.search(r'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, flags=re.I | re.S)
        if m:
            try:
                data = json.loads(m.group(1))
            except Exception:
                data = None
            if isinstance(data, dict):
                # Find strings that look like hostnames/paths
                strings = set()
                stack = [data]
                while stack:
                    cur = stack.pop()
                    if isinstance(cur, dict):
                        stack.extend(cur.values())
                    elif isinstance(cur, list):
                        stack.extend(cur)
                    elif isinstance(cur, str):
                        if "wolt" in cur.lower() or "api" in cur.lower() or "graphql" in cur.lower():
                            if len(cur) < 200:
                                strings.add(cur)
                if strings:
                    print(" next_data_strings_sample", len(strings))
                    for s in sorted(strings)[:60]:
                        print("  ", s)

        candidates = [
            # Older / guessed patterns
            f"https://restaurant-api.wolt.com/v1/pages/venue/slug/{slug}",
            f"https://restaurant-api.wolt.com/v1/pages/venue/{slug}",
            f"https://restaurant-api.wolt.com/v1/venues/slug/{slug}",
            f"https://restaurant-api.wolt.com/v1/venues/{slug}",
            f"https://restaurant-api.wolt.com/v1/venues?slug={slug}",
            f"https://restaurant-api.wolt.com/v1/restaurant/{slug}",
            f"https://restaurant-api.wolt.com/v1/restaurants/{slug}",
            # Locale / geo variants
            f"https://restaurant-api.wolt.com/v1/venues/slug/{slug}?locale=ru_KZ",
            f"https://restaurant-api.wolt.com/v1/venues/slug/{slug}?language=ru",
            f"https://restaurant-api.wolt.com/v1/venues/slug/{slug}?lat=43.238&lon=76.945",
        ]
        print("\n===", slug, "===")
        interesting = 0
        for c in candidates:
            if try_get_json(c, show_404=False, referer=page):
                interesting += 1
        if interesting == 0:
            print(" no working endpoint found in candidate list")


if __name__ == "__main__":
    main()
