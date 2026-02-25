from __future__ import annotations

import argparse
import asyncio
import re
import sys
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Allow running the script from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.google_places import GooglePlacesClient


DISHES_FULL_COLUMNS = [
    "id",
    "name",
    "category",
    "cuisines",
    "price",
    "ingredients",
    "image_url",
    "created_at",
]


@dataclass(frozen=True)
class MenuImageRow:
    id: int
    restaurant_id: int
    img_url: str  # Places photo resource name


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


def _sql_created_at_default() -> str:
    # Matches dump default current_timestamp()
    return "CURRENT_TIMESTAMP()"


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


def _common_header(title: str, now: str) -> str:
    return "\n".join(
        [
            f"-- {title}",
            "-- Source: Google Places Photos + local OCR",
            f"-- UTC generated_at: {now}",
            "",
            'SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";',
            "START TRANSACTION;",
            'SET time_zone = "+00:00";',
            "/*!40101 SET NAMES utf8mb4 */;",
            "",
        ]
    )


def _parse_menu_images_from_sql(sql_text: str) -> list[MenuImageRow]:
    """Parse INSERT rows for restaurant_menu_images.

    We only need: (id, restaurant_id, img_url, ...)
    Works for our generated files where values are emitted as:
    (id, restaurant_id, 'img_url', 'google_places', 'YYYY-MM-DD ...', NULL)
    """

    inserts = []

    # Find each INSERT INTO `restaurant_menu_images` ... VALUES ... ; block
    block_re = re.compile(
        r"INSERT INTO `restaurant_menu_images`\s*\(.*?\)\s*VALUES\s*(.*?);",
        re.IGNORECASE | re.DOTALL,
    )
    for m in block_re.finditer(sql_text):
        values_blob = m.group(1)
        # Extract tuples: (...) separated by commas/newlines.
        for inner in _iter_sql_top_level_tuple_inners(values_blob):
            row = inner.strip()
            # Split by commas not inside quotes (simple, good enough for our generator).
            parts = _split_csv_like(row)
            if len(parts) < 3:
                continue
            try:
                rid = int(parts[0].strip())
                restaurant_id = int(parts[1].strip())
            except ValueError:
                continue
            img = _unquote_sql_string(parts[2].strip())
            if not img:
                continue
            inserts.append(MenuImageRow(id=rid, restaurant_id=restaurant_id, img_url=img))

    return inserts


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


def _iter_sql_top_level_tuple_inners(s: str):
    """Yield tuple inners for top-level '(...)' groups, quote-aware.

    Needed because dish names or other strings can contain parentheses.
    """
    in_quote = False
    depth = 0
    start = None
    i = 0
    while i < len(s):
        ch = s[i]
        if in_quote:
            if ch == "\\":
                i += 2
                continue
            if ch == "'":
                # SQL escape for quote inside string: ''
                if i + 1 < len(s) and s[i + 1] == "'":
                    i += 2
                    continue
                in_quote = False
                i += 1
                continue
            i += 1
            continue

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
                    yield s[start + 1 : i]
                    start = None
            i += 1
            continue
        i += 1


def _unquote_sql_string(token: str) -> str:
    if token.upper() == "NULL":
        return ""
    if len(token) >= 2 and token[0] == "'" and token[-1] == "'":
        inner = token[1:-1]
        # Reverse minimal escaping that our exporter uses
        inner = inner.replace("\\'", "'")
        inner = inner.replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t")
        inner = inner.replace("\\\\", "\\")
        return inner
    return token


def _ocr_image_bytes(
    image_bytes: bytes,
    *,
    tesseract_cmd: str,
    tesseract_lang: str,
    tesseract_psm: int = 6,
    tesseract_oem: int = 1,
) -> str:
    """Run local OCR via the Tesseract CLI (no Python imaging deps)."""

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        img_path = td_path / "menu.jpg"
        out_base = td_path / "out"

        img_path.write_bytes(image_bytes)

        cmd = [
            tesseract_cmd,
            str(img_path),
            str(out_base),
            "-l",
            str(tesseract_lang),
            "--oem",
            str(int(tesseract_oem)),
            "--psm",
            str(int(tesseract_psm)),
        ]

        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            stderr = (proc.stderr or "").strip()
            stdout = (proc.stdout or "").strip()
            details = (stderr or stdout)[:2000]
            raise RuntimeError(f"Tesseract failed (exit={proc.returncode}): {details}")

        txt_path = Path(f"{out_base}.txt")
        if not txt_path.exists():
            return ""

        return txt_path.read_text(encoding="utf-8", errors="replace").strip()


def _resolve_tesseract_cmd(tesseract_cmd: str | None) -> str:
    if tesseract_cmd and tesseract_cmd.strip():
        cmd = tesseract_cmd.strip().strip('"')
        if Path(cmd).exists():
            return cmd

    which = shutil.which("tesseract")
    if which:
        return which

    candidates = [
        r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe",
        r"C:\\Program Files (x86)\\Tesseract-OCR\\tesseract.exe",
    ]
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(str(Path(local) / "Programs" / "Tesseract-OCR" / "tesseract.exe"))
    for p in candidates:
        if p and Path(p).exists():
            return p

    return "tesseract"


def _ensure_tesseract_available(*, tesseract_cmd: str | None) -> str:
    resolved = _resolve_tesseract_cmd(tesseract_cmd)
    try:
        proc = subprocess.run([resolved, "--version"], capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr or proc.stdout)
    except Exception as e:
        raise RuntimeError(
            "Tesseract OCR binary was not found. Install it on Windows (e.g. 'winget install UB-Mannheim.TesseractOCR') "
            "and/or pass --tesseract-cmd with a full path to tesseract.exe."
        ) from e

    return resolved


_price_re = re.compile(
    r"(?P<price>\d{2,6}(?:[\.,]\d{1,2})?)\s*(?:₸|тг|тенге|KZT|₽|руб|\$|€)?\s*$",
    re.IGNORECASE,
)


def _extract_items_from_ocr(text: str) -> list[tuple[str, float | None]]:
    """Very simple parser: line -> (name, price?)."""

    items: list[tuple[str, float | None]] = []
    for raw_line in text.splitlines():
        line = " ".join(raw_line.strip().split())
        if not line:
            continue
        if len(line) < 3:
            continue
        m = _price_re.search(line)
        if m:
            price_s = m.group("price").replace(",", ".")
            try:
                price = float(price_s)
            except ValueError:
                price = None
            name = line[: m.start()].strip(" .-–—\t")
            if not name:
                continue
            items.append((name, price))
        else:
            # keep line as dish name without price if it looks like a dish
            if any(ch.isdigit() for ch in line):
                continue
            if len(line) > 80:
                continue
            items.append((line, None))

    # Deduplicate by name within one photo
    seen: set[str] = set()
    uniq: list[tuple[str, float | None]] = []
    for n, p in items:
        key = n.lower()
        if key in seen:
            continue
        seen.add(key)
        uniq.append((n, p))

    return uniq


async def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Fetch Google Places photo references from SQL, run local OCR, and generate MariaDB SQL: "
            "UPDATE restaurant_menu_images.ocr_text + INSERT dishes + INSERT restaurant_dishes."
        )
    )
    parser.add_argument("--dump", required=True, help="Path to existing phpMyAdmin dump .sql")
    parser.add_argument(
        "--combined-sql",
        required=True,
        help="Path to 99_all_steps_combined.sql (must include INSERT restaurant_menu_images)",
    )
    parser.add_argument("--out", required=True, help="Output SQL file path")
    parser.add_argument("--max-images", type=int, default=0, help="0 = no limit")
    parser.add_argument("--tesseract-lang", type=str, default="rus+eng", help="e.g. rus+eng")
    parser.add_argument(
        "--tesseract-cmd",
        type=str,
        default=None,
        help="Optional path to tesseract.exe (useful on Windows without restarting terminal)",
    )
    parser.add_argument("--photo-max-width", type=int, default=1600)
    parser.add_argument("--photo-max-height", type=int, default=1600)
    parser.add_argument("--debug", action="store_true", help="Print first fetch/OCR errors")
    parser.add_argument(
        "--concurrency",
        type=int,
        default=3,
        help="How many photos to fetch+OCR in parallel (default 3)",
    )
    parser.add_argument(
        "--emit-dishes",
        action="store_true",
        help="Also parse OCR text into dish rows and restaurant_dishes links (disabled by default).",
    )
    parser.add_argument(
        "--tesseract-psm",
        type=int,
        default=6,
        help="Tesseract page segmentation mode (default 6).",
    )
    parser.add_argument(
        "--tesseract-oem",
        type=int,
        default=1,
        help="Tesseract OCR engine mode (default 1).",
    )
    args = parser.parse_args()

    dump_text = Path(args.dump).read_text(encoding="utf-8", errors="replace")
    combined_text = Path(args.combined_sql).read_text(encoding="utf-8", errors="replace")

    # Use dump + combined to avoid ID collisions with dishes/relations already inserted by combined SQL.
    id_source_text = dump_text + "\n" + combined_text

    menu_images = _parse_menu_images_from_sql(combined_text)
    if args.max_images and args.max_images > 0:
        menu_images = menu_images[: int(args.max_images)]

    max_dish_id = _extract_max_id(id_source_text, "dishes", "id")
    max_rel_id = _extract_max_id(id_source_text, "restaurant_dishes", "id")

    next_dish_id = max_dish_id + 1
    next_rel_id = max_rel_id + 1

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    client = GooglePlacesClient()
    if not client.api_key:
        raise RuntimeError("GOOGLE_PLACES_API_KEY is not set")

    resolved_tesseract = _ensure_tesseract_available(tesseract_cmd=args.tesseract_cmd)
    if args.debug:
        print(f"Using tesseract: {resolved_tesseract}")

    updates: list[str] = []
    dish_rows: list[str] = []
    rel_rows: list[str] = []

    fetch_fail = 0
    ocr_fail = 0

    sem = asyncio.Semaphore(max(1, int(args.concurrency)))

    async def process_one(mi: MenuImageRow):
        nonlocal fetch_fail, ocr_fail
        async with sem:
            try:
                image_bytes, _ctype = await client.fetch_photo_bytes(
                    mi.img_url,
                    max_width_px=int(args.photo_max_width),
                    max_height_px=int(args.photo_max_height),
                )
            except Exception as e:
                fetch_fail += 1
                if args.debug and fetch_fail == 1:
                    print(f"Photo fetch failed: {e}")
                return mi, None, []

            try:
                text = await asyncio.to_thread(
                    _ocr_image_bytes,
                    image_bytes,
                    tesseract_cmd=resolved_tesseract,
                    tesseract_lang=str(args.tesseract_lang),
                    tesseract_psm=int(args.tesseract_psm),
                    tesseract_oem=int(args.tesseract_oem),
                )
            except Exception as e:
                ocr_fail += 1
                if args.debug and ocr_fail == 1:
                    print(f"OCR failed: {e}")
                return mi, None, []

            if not text:
                return mi, None, []
            items = _extract_items_from_ocr(text) if args.emit_dishes else []
            return mi, text, items

    results = []
    total = len(menu_images)
    tasks = [asyncio.create_task(process_one(mi)) for mi in menu_images]
    try:
        for i, t in enumerate(asyncio.as_completed(tasks), start=1):
            if i == 1 or i % 10 == 0:
                print(f"OCR progress: {i}/{total}")
            results.append(await t)
    except (asyncio.CancelledError, KeyboardInterrupt):
        # Keep whatever already completed; cancel the rest and proceed to write a partial SQL.
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    # Deterministic ordering: apply updates and IDs in restaurant_menu_images id order
    results.sort(key=lambda r: r[0].id)
    for mi, text, items in results:
        if not text:
            continue

        updates.append(
            f"UPDATE `restaurant_menu_images` SET `ocr_text`={_sql_str(text)} WHERE `id`={mi.id} AND `ocr_text` IS NULL;"
        )
        for name, price in items:
            dish_id = next_dish_id
            next_dish_id += 1

            dish_rows.append(
                "(" + ", ".join(
                    [
                        str(dish_id),
                        _sql_str(name),
                        "NULL",  # category
                        "NULL",  # cuisines
                        _sql_num(round(price, 2)) if price is not None else "NULL",
                        "NULL",  # ingredients
                        "NULL",  # image_url
                        _sql_created_at_default(),
                    ]
                ) + ")"
            )

            rel_id = next_rel_id
            next_rel_id += 1
            rel_rows.append(f"({rel_id}, {mi.restaurant_id}, {dish_id})")

    out_sql = (
        _common_header("STEP OCR: fill menu text from photos (local OCR)", now)
        + ("\n".join(updates) + "\n\n" if updates else "-- no ocr updates\n\n")
        + (
            _common_header("STEP OCR: dishes from OCR (INSERT dishes)", now)
            + "INSERT INTO `dishes` (`id`,`name`,`category`,`cuisines`,`price`,`ingredients`,`image_url`,`created_at`) VALUES\n"
            + (",\n".join(dish_rows) if dish_rows else "-- no dishes")
            + (";\n\n" if dish_rows else "\n\n")
            + _common_header("STEP OCR: links (INSERT restaurant_dishes)", now)
            + "INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES\n"
            + (",\n".join(rel_rows) if rel_rows else "-- no links")
            + (";\n" if rel_rows else "\n")
            if args.emit_dishes
            else ""
        )
        + "COMMIT;\n"
    )

    Path(args.out).write_text(out_sql, encoding="utf-8")
    print(f"Wrote: {args.out}")
    print(f"OCR updated images: {len(updates)}")
    print(f"OCR dishes: {len(dish_rows)}")
    print(f"OCR links: {len(rel_rows)}")
    print(f"Photo fetch failures: {fetch_fail}")
    print(f"OCR failures: {ocr_fail}")


if __name__ == "__main__":
    asyncio.run(main())
