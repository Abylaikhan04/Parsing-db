from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MenuItemInput:
    name: str
    price: float | None = None
    currency: str = "RUB"
    weight: str | None = None
    available: bool = True


def parse_structured_menu(payload: dict) -> list[MenuItemInput]:
    """Принимает структурированный JSON меню.

    Ожидаемый формат (пример):
    {
      "items": [
        {"name": "Борщ", "price": 350, "currency": "RUB", "weight": "300g", "available": true}
      ]
    }
    """

    items = payload.get("items")
    if not isinstance(items, list):
        raise ValueError("menu payload must contain list field 'items'")

    parsed: list[MenuItemInput] = []
    for item in items:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        parsed.append(
            MenuItemInput(
                name=str(item["name"]),
                price=(float(item["price"]) if item.get("price") is not None else None),
                currency=str(item.get("currency") or "RUB"),
                weight=(str(item["weight"]) if item.get("weight") is not None else None),
                available=bool(item.get("available", True)),
            )
        )

    return parsed
