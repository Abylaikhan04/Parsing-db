from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from urllib.parse import quote_plus


def _iter_insert_tuples(sql_text: str) -> list[str]:
    """Return raw tuple strings inside INSERT ... VALUES ( ... ),( ... );

    We do a small state machine to avoid being confused by commas inside quotes.
    """

    # NOTE: Do NOT use word-boundaries (\b) around backticked identifiers.
    # ` is a non-word char, so `restaurants`\b would never match.
    m = re.search(r"INSERT\s+INTO\s+`restaurants`.*?VALUES\s*", sql_text, flags=re.IGNORECASE | re.DOTALL)
    if not m:
        return []

    i = m.end()

    # Read until ';' (end of INSERT)
    end = sql_text.find(";", i)
    if end == -1:
        end = len(sql_text)

    block = sql_text[i:end]

    tuples: list[str] = []
    in_str = False
    esc = False
    depth = 0
    start = None

    for idx, ch in enumerate(block):
        if in_str:
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == "'":
                in_str = False
            continue

        # not in string
        if ch == "'":
            in_str = True
            continue

        if ch == "(":
            if depth == 0:
                start = idx
            depth += 1
            continue

        if ch == ")":
            if depth > 0:
                depth -= 1
                if depth == 0 and start is not None:
                    tuples.append(block[start : idx + 1])
                    start = None
            continue

    return tuples


def _split_sql_tuple(raw: str) -> list[str]:
    """Split a '(a, b, ...)' tuple into raw token strings, preserving quoted strings."""

    s = raw.strip()
    if not (s.startswith("(") and s.endswith(")")):
        return []

    inner = s[1:-1]
    parts: list[str] = []
    buf: list[str] = []

    in_str = False
    esc = False

    for ch in inner:
        if in_str:
            buf.append(ch)
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == "'":
                in_str = False
            continue

        # not in string
        if ch == "'":
            in_str = True
            buf.append(ch)
            continue

        if ch == ",":
            parts.append("".join(buf).strip())
            buf = []
            continue

        buf.append(ch)

    if buf:
        parts.append("".join(buf).strip())

    return parts


def _unquote_sql_string(token: str) -> str | None:
    t = token.strip()
    if t.upper() == "NULL":
        return None
    if len(t) >= 2 and t[0] == "'" and t[-1] == "'":
        body = t[1:-1]
        # MySQL-style backslash escaping (minimal)
        body = body.replace("\\'", "'")
        body = body.replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t")
        body = body.replace("\\\\", "\\")
        return body
    return t


def _google_search_url(query: str) -> str:
    return "https://www.google.com/search?q=" + quote_plus(query)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract restaurants (id, name, address) from step1 SQL and create a CSV template "
            "for mapping restaurants to delivery platform URLs (wolt/yandex/glovo)."
        )
    )
    parser.add_argument("--step1-sql", required=True, help="Path to 01_step1_*_restaurants_candidates.sql")
    parser.add_argument("--out", required=True, help="Output CSV path")
    parser.add_argument("--limit", type=int, default=200, help="How many restaurants to export")
    parser.add_argument(
        "--start-index",
        type=int,
        default=0,
        help="0-based index inside the INSERT list (0 = first restaurant in file)",
    )
    parser.add_argument(
        "--platform",
        type=str,
        default="wolt",
        help="Default platform value to prefill in CSV (wolt/yandex/glovo/other)",
    )
    parser.add_argument(
        "--city",
        type=str,
        default="Алматы",
        help="City hint used for search queries",
    )

    args = parser.parse_args()

    sql_path = Path(args.step1_sql)
    sql_text = sql_path.read_text(encoding="utf-8", errors="replace")

    raw_tuples = _iter_insert_tuples(sql_text)
    if not raw_tuples:
        raise SystemExit("Could not find INSERT INTO `restaurants` ... VALUES block in step1 SQL")

    start = max(0, int(args.start_index))
    limit = int(args.limit)
    if limit <= 0:
        # 0 or negative means "all restaurants"
        end = len(raw_tuples)
    else:
        end = min(len(raw_tuples), start + limit)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, str]] = []

    for raw in raw_tuples[start:end]:
        parts = _split_sql_tuple(raw)
        if len(parts) < 3:
            continue

        # Step1 format: (id, 'name', 'address', ...)
        try:
            rest_id = int(parts[0].strip())
        except ValueError:
            continue

        name = _unquote_sql_string(parts[1]) or ""
        address = _unquote_sql_string(parts[2]) or ""

        base_q = f"{name} {args.city} {address}".strip()

        row = {
            "restaurant_id": str(rest_id),
            "name": name,
            "address": address,
            "platform": str(args.platform).strip(),
            "url": "",
            "status": "todo",
            "notes": "",
            "search_wolt": _google_search_url(f"site:wolt.com {base_q}"),
            "search_yandex": _google_search_url(f"site:eda.yandex.kz {base_q}"),
            "search_glovo": _google_search_url(f"site:glovoapp.com {base_q}"),
        }
        rows.append(row)

    fieldnames = [
        "restaurant_id",
        "name",
        "address",
        "platform",
        "url",
        "status",
        "notes",
        "search_wolt",
        "search_yandex",
        "search_glovo",
    ]

    # Use UTF-8 with BOM for better compatibility with Excel on Windows.
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote: {out_path}")
    print(f"Rows: {len(rows)} (from tuple index {start}..{end-1})")


if __name__ == "__main__":
    main()
