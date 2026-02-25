from __future__ import annotations

from pydantic import BaseModel


class RestaurantOut(BaseModel):
    id: int
    name: str
    address: str | None = None
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    rating: float | None = None
    external_place_id: str | None = None


class DishOut(BaseModel):
    id: int
    name: str
    normalized_name: str


class MenuItemOut(BaseModel):
    id: int
    restaurant_id: int
    dish: DishOut
    price: float | None = None
    currency: str
    weight: str | None = None
    available: bool


class DishSearchResult(BaseModel):
    dish: DishOut
    restaurants_count: int
