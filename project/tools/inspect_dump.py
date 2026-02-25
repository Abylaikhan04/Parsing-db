from __future__ import annotations

import re
from pathlib import Path

DUMP_PATH = Path(r"c:\Users\777\OneDrive\Desktop\project\p-353140_restor_one_db (14).sql")
QUERY = "манты"


def main() -> None:
    text = DUMP_PATH.read_text("utf-8", errors="ignore")

    # Extract dish ids where dish name contains QUERY (case-insensitive)
    # Matches tuples that start like: (195, 'Манты', 'Категория', ...)
    dish_tuple = re.compile(r"\((\d+)\s*,\s*'([^']*)'\s*,\s*'([^']*)'", re.IGNORECASE)
    dish_ids: set[int] = set()
    dish_samples: list[tuple[int, str, str]] = []

    for m in dish_tuple.finditer(text):
        dish_id = int(m.group(1))
        name = m.group(2)
        if QUERY in name.lower():
            dish_ids.add(dish_id)
            if len(dish_samples) < 20:
                dish_samples.append((dish_id, name, m.group(3)))

    print(f"Dump: {DUMP_PATH.name}")
    print(f"Query: {QUERY}")
    print(f"Dishes containing '{QUERY}': {len(dish_ids)}")
    for row in dish_samples[:10]:
        print("  dish:", row)

    # Find restaurant_dishes links (id, restaurant_id, dish_id)
    link_tuple = re.compile(r"\((\d+)\s*,\s*(\d+)\s*,\s*(\d+)\)\s*(?:,|;)")
    restaurant_ids: set[int] = set()
    links: list[tuple[int, int, int]] = []

    for m in link_tuple.finditer(text):
        link_id = int(m.group(1))
        rest_id = int(m.group(2))
        dish_id = int(m.group(3))
        if dish_id in dish_ids:
            restaurant_ids.add(rest_id)
            if len(links) < 50:
                links.append((link_id, rest_id, dish_id))

    print(f"Links in restaurant_dishes for these dish_ids: {sum(1 for _ in links)} (showing up to 50)")
    for row in links[:10]:
        print("  link:", row)
    print(f"Unique restaurants linked: {len(restaurant_ids)}")

    # Extract restaurant names for those restaurant_ids
    lower = text.lower()
    idx = lower.find("insert into `restaurants`")
    if idx == -1:
        idx = lower.find("insert into restaurants")

    rest_text = text[idx : idx + 8_000_000] if idx != -1 else text
    rest_tuple = re.compile(r"\((\d+)\s*,\s*'([^']*)'", re.IGNORECASE)
    rest_names: dict[int, str] = {}
    for m in rest_tuple.finditer(rest_text):
        rid = int(m.group(1))
        if rid in restaurant_ids and rid not in rest_names:
            rest_names[rid] = m.group(2)
            if len(rest_names) == len(restaurant_ids):
                break

    print("Restaurants expected from dish search (first 30):")
    for rid in sorted(rest_names)[:30]:
        print(f"  {rid}: {rest_names[rid]}")

    missing = sorted(restaurant_ids - rest_names.keys())
    print(f"Linked restaurants without parsed names: {len(missing)}")
    if missing:
        print("  sample:", missing[:20])


if __name__ == "__main__":
    main()
