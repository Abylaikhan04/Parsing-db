from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path


RESTAURANTS_FULL_COLUMNS: list[str] = [
    "id",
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
    "created_at",
    "img_url",
    "status",
    "business_status",
    "rejection_reason",
    "verified_at",
    "verified_by",
    "bin",
    "owner_name",
    "is_open",
]


DISHES_FULL_COLUMNS: list[str] = [
    "id",
    "name",
    "category",
    "cuisines",
    "price",
    "ingredients",
    "image_url",
    "created_at",
]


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
        for num in re.findall(r"\(\s*(\d+)\s*,", block):
            try:
                max_id = max(max_id, int(num))
            except ValueError:
                pass
    return max_id


@dataclass(frozen=True)
class Offsets:
    restaurants: int
    dishes: int
    restaurant_dishes: int
    menu_images: int


def _rewrite_insert_tuples_ints(text: str, table: str, rewrite_tuple) -> str:
    """Rewrite tuples inside INSERT INTO `table` ... VALUES (...),(...);"""

    block_re = re.compile(
        rf"(INSERT INTO `{re.escape(table)}`\s*\(.*?\)\s*VALUES\s*)(.*?)(;)",
        re.IGNORECASE | re.DOTALL,
    )

    def repl(m: re.Match[str]) -> str:
        head, body, tail = m.group(1), m.group(2), m.group(3)
        return head + _rewrite_insert_body_tuples(body, rewrite_tuple) + tail

    return block_re.sub(repl, text)


def _rewrite_insert_body_tuples(body: str, rewrite_tuple) -> str:
    """Rewrite each top-level tuple '(...)' in an INSERT VALUES body.

    This parser is quote-aware and supports nested parentheses (e.g., CURRENT_TIMESTAMP()).
    It's required because dish/restaurant names may contain parentheses.
    """

    out: list[str] = []
    last = 0
    for start, end, inner in _iter_sql_top_level_tuples(body):
        out.append(body[last:start])
        out.append("(" + rewrite_tuple(inner) + ")")
        last = end
    out.append(body[last:])
    return "".join(out)


def _iter_sql_top_level_tuples(s: str):
    in_quote = False
    depth = 0
    start = None
    i = 0
    while i < len(s):
        ch = s[i]

        if in_quote:
            if ch == "\\":
                # backslash escape, keep next char as literal
                i += 2
                continue
            if ch == "'":
                # SQL standard escape for single quote inside string: ''
                if i + 1 < len(s) and s[i + 1] == "'":
                    i += 2
                    continue
                in_quote = False
                i += 1
                continue
            i += 1
            continue

        # not in quote
        if ch == "'":
            in_quote = True
            i += 1
            continue
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
            i += 1
            continue
        if ch == ")":
            if depth > 0:
                depth -= 1
                if depth == 0 and start is not None:
                    yield start, i + 1, s[start + 1 : i]
                    start = None
            i += 1
            continue

        i += 1


def _split_csv_like(s: str) -> list[str]:
    out: list[str] = []
    buf: list[str] = []
    in_quote = False
    esc = False
    for ch in s:
        if esc:
            buf.append(ch)
            esc = False
            continue
        if ch == "\\":
            buf.append(ch)
            esc = True
            continue
        if ch == "'":
            buf.append(ch)
            in_quote = not in_quote
            continue
        if ch == "," and not in_quote:
            out.append("".join(buf).strip())
            buf = []
            continue
        buf.append(ch)
    if buf:
        out.append("".join(buf).strip())
    return out


def _join_csv(parts: list[str]) -> str:
    return ", ".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Fix IDs in already generated stepwise SQL files so they don't conflict with an existing dump. "
            "Creates a new folder with renumbered SQL (recommended to import)."
        )
    )
    parser.add_argument("--dump", required=True, help="Path to existing phpMyAdmin dump .sql")
    parser.add_argument("--in-dir", required=True, help="Existing exports folder with stepwise SQL")
    parser.add_argument("--out-dir", required=True, help="Output folder for renumbered SQL")
    parser.add_argument(
        "--expand-schema",
        action="store_true",
        help=(
            "Rewrite INSERT INTO `restaurants` and `dishes` blocks to use the full column lists from the dump schema, "
            "filling unknown fields with NULL/defaults (CURRENT_TIMESTAMP(), 'pending', etc.)."
        ),
    )
    args = parser.parse_args()

    dump_text = Path(args.dump).read_text(encoding="utf-8", errors="replace")

    off = Offsets(
        restaurants=_extract_max_id(dump_text, "restaurants", "id"),
        dishes=_extract_max_id(dump_text, "dishes", "id"),
        restaurant_dishes=_extract_max_id(dump_text, "restaurant_dishes", "id"),
        menu_images=_extract_max_id(dump_text, "restaurant_menu_images", "id"),
    )

    in_dir = Path(args.in_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for src in sorted(in_dir.glob("*.sql")):
        text = src.read_text(encoding="utf-8", errors="replace")

        if args.expand_schema:
            text = _expand_insert_to_full_schema(text)

        # restaurants insert (id offset)
        text = _rewrite_insert_tuples_ints(
            text,
            "restaurants",
            lambda inner: _rewrite_tuple_first_int(inner, off.restaurants),
        )

        # dishes insert (id offset)
        text = _rewrite_insert_tuples_ints(
            text,
            "dishes",
            lambda inner: _rewrite_tuple_first_int(inner, off.dishes),
        )

        # restaurant_dishes insert: (id, restaurant_id, dish_id)
        text = _rewrite_insert_tuples_ints(
            text,
            "restaurant_dishes",
            lambda inner: _rewrite_restaurant_dishes_tuple(
                inner, off.restaurant_dishes, off.restaurants, off.dishes
            ),
        )

        # restaurant_menu_images insert: (id, restaurant_id, img_url, ...)
        text = _rewrite_insert_tuples_ints(
            text,
            "restaurant_menu_images",
            lambda inner: _rewrite_menu_images_tuple(inner, off.menu_images, off.restaurants),
        )

        # UPDATE restaurants ... WHERE `id`=N
        text = re.sub(
            r"(WHERE\s+`id`\s*=\s*)(\d+)",
            lambda m: m.group(1) + str(int(m.group(2)) + off.restaurants),
            text,
            flags=re.IGNORECASE,
        )

        (out_dir / src.name).write_text(text, encoding="utf-8")

    # also write a quick note
    (out_dir / "_offsets.txt").write_text(
        f"restaurants_offset={off.restaurants}\n"
        f"dishes_offset={off.dishes}\n"
        f"restaurant_dishes_offset={off.restaurant_dishes}\n"
        f"restaurant_menu_images_offset={off.menu_images}\n",
        encoding="utf-8",
    )


def _rewrite_tuple_first_int(inner: str, offset: int) -> str:
    parts = _split_csv_like(inner)
    if not parts:
        return inner
    try:
        parts[0] = str(int(parts[0]) + offset)
    except ValueError:
        return inner
    return _join_csv(parts)


def _expand_insert_to_full_schema(text: str) -> str:
    text = _rewrite_insert_block(
        text,
        "restaurants",
        RESTAURANTS_FULL_COLUMNS,
        _expand_restaurants_tuple,
    )
    text = _rewrite_insert_block(
        text,
        "dishes",
        DISHES_FULL_COLUMNS,
        _expand_dishes_tuple,
    )
    return text


def _rewrite_insert_block(text: str, table: str, full_cols: list[str], expand_tuple) -> str:
    block_re = re.compile(
        rf"(INSERT INTO `{re.escape(table)}`\s*)\((.*?)\)\s*(VALUES\s*)(.*?)(;)",
        re.IGNORECASE | re.DOTALL,
    )

    def repl(m: re.Match[str]) -> str:
        head_prefix = m.group(1)
        cols_part = m.group(2)
        values_kw = m.group(3)
        body = m.group(4)
        tail = m.group(5)

        existing_cols = re.findall(r"`([^`]+)`", cols_part)
        if not existing_cols:
            return m.group(0)

        def rewrite_tuple(inner: str) -> str:
            parts = _split_csv_like(inner)
            if len(parts) != len(existing_cols):
                return inner
            row = dict(zip(existing_cols, parts, strict=False))
            expanded = expand_tuple(row)
            # ensure final order
            ordered = [expanded.get(c, "NULL") for c in full_cols]
            return _join_csv(ordered)

        new_body = _rewrite_insert_body_tuples(body, rewrite_tuple)
        new_cols_sql = ",".join(f"`{c}`" for c in full_cols)
        return f"{head_prefix}({new_cols_sql}) {values_kw}{new_body}{tail}"

    return block_re.sub(repl, text)


def _expand_restaurants_tuple(row: dict[str, str]) -> dict[str, str]:
    # Defaults from dump schema
    expanded: dict[str, str] = {k: "NULL" for k in RESTAURANTS_FULL_COLUMNS}

    for k, v in row.items():
        expanded[k] = v

    # required/default-like fields
    if expanded.get("avg_price_source") in (None, "NULL"):
        expanded["avg_price_source"] = "'auto'"
    if expanded.get("created_at") in (None, "NULL"):
        expanded["created_at"] = "CURRENT_TIMESTAMP()"
    if expanded.get("status") in (None, "NULL"):
        expanded["status"] = "'pending'"
    if expanded.get("business_status") in (None, "NULL"):
        expanded["business_status"] = "'pending'"
    if expanded.get("is_open") in (None, "NULL"):
        expanded["is_open"] = "1"

    return expanded


def _expand_dishes_tuple(row: dict[str, str]) -> dict[str, str]:
    expanded: dict[str, str] = {k: "NULL" for k in DISHES_FULL_COLUMNS}
    for k, v in row.items():
        expanded[k] = v
    if expanded.get("created_at") in (None, "NULL"):
        expanded["created_at"] = "CURRENT_TIMESTAMP()"
    return expanded


def _rewrite_restaurant_dishes_tuple(inner: str, rel_off: int, rest_off: int, dish_off: int) -> str:
    parts = _split_csv_like(inner)
    if len(parts) < 3:
        return inner
    try:
        parts[0] = str(int(parts[0]) + rel_off)
        parts[1] = str(int(parts[1]) + rest_off)
        parts[2] = str(int(parts[2]) + dish_off)
    except ValueError:
        return inner
    return _join_csv(parts)


def _rewrite_menu_images_tuple(inner: str, img_off: int, rest_off: int) -> str:
    parts = _split_csv_like(inner)
    if len(parts) < 2:
        return inner
    try:
        parts[0] = str(int(parts[0]) + img_off)
        parts[1] = str(int(parts[1]) + rest_off)
    except ValueError:
        return inner
    return _join_csv(parts)


if __name__ == "__main__":
    main()
