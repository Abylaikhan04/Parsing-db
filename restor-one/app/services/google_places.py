from __future__ import annotations

from dataclasses import dataclass

import asyncio
import os

import httpx


@dataclass(frozen=True)
class PlacesRestaurant:
    name: str
    address: str | None
    latitude: float | None
    longitude: float | None
    rating: float | None
    external_place_id: str
    phone: str | None = None
    website: str | None = None
    types: list[str] | None = None
    photo_names: list[str] | None = None


class GooglePlacesClient:
    """Минимальный клиент под будущую интеграцию.

    Сейчас сделан так, чтобы проект компилировался и имел понятную точку расширения.
    """

    def __init__(self, api_key: str | None = None) -> None:
        if api_key is not None:
            self.api_key = api_key
            return

        env_key = os.environ.get("GOOGLE_PLACES_API_KEY")
        if env_key:
            self.api_key = env_key
            return

        # Lazy import to avoid requiring full app deps (pydantic-settings, etc.)
        # when using this client from standalone scripts.
        try:
            from app.config import settings  # type: ignore

            self.api_key = settings.google_places_api_key
        except Exception:
            self.api_key = None

    async def fetch_photo_bytes(
        self,
        photo_name: str,
        *,
        max_width_px: int = 1600,
        max_height_px: int = 1600,
    ) -> tuple[bytes, str | None]:
        """Download a Places photo by its resource name.

        photo_name example: "places/ChIJ.../photos/A...".
        Returns (bytes, content_type).
        """

        if not self.api_key:
            raise RuntimeError("GOOGLE_PLACES_API_KEY is not set")

        name = (photo_name or "").strip()
        if not name:
            raise ValueError("photo_name is empty")

        url = f"https://places.googleapis.com/v1/{name}/media"
        params = {
            "maxWidthPx": int(max_width_px),
            "maxHeightPx": int(max_height_px),
        }
        headers = {
            "X-Goog-Api-Key": self.api_key,
        }

        async with httpx.AsyncClient(timeout=45, follow_redirects=True) as client:
            try:
                resp = await client.get(url, headers=headers, params=params)
                resp.raise_for_status()
            except httpx.HTTPStatusError as e:
                body = ""
                try:
                    body = e.response.text
                except Exception:
                    body = ""
                raise RuntimeError(
                    f"Google Places Photos error: HTTP {e.response.status_code}. Body: {body[:2000]}"
                ) from e

        return resp.content, resp.headers.get("content-type")

    async def search_restaurants(
        self,
        query: str,
        *,
        included_type: str | None = "restaurant",
        location_bias: dict | None = None,
        max_result_count: int = 20,
        page_token: str | None = None,
        language_code: str | None = "ru",
        region_code: str | None = "KZ",
    ) -> tuple[list[PlacesRestaurant], str | None]:
        if not self.api_key:
            raise RuntimeError("GOOGLE_PLACES_API_KEY is not set")

        # NOTE: Это шаблон. Для продакшена нужно корректно выбрать endpoint (Places API v1/v2)
        # и структуру ответа. Здесь оставляем намеренно минимально.
        url = "https://places.googleapis.com/v1/places:searchText"
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.location,places.rating,places.internationalPhoneNumber,places.nationalPhoneNumber,places.websiteUri,places.types,places.photos",
        }

        payload: dict = {
            "textQuery": query,
            "maxResultCount": max_result_count,
        }
        if included_type:
            payload["includedType"] = included_type
        if location_bias:
            payload["locationBias"] = location_bias
        if page_token:
            payload["pageToken"] = page_token
        if language_code:
            payload["languageCode"] = language_code
        if region_code:
            payload["regionCode"] = region_code

        async with httpx.AsyncClient(timeout=30) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
            except httpx.HTTPStatusError as e:
                body = ""
                try:
                    body = e.response.text
                except Exception:
                    body = ""
                raise RuntimeError(
                    f"Google Places API error: HTTP {e.response.status_code}. Body: {body[:2000]}"
                ) from e

            data = resp.json()

        next_page_token = data.get("nextPageToken")

        results: list[PlacesRestaurant] = []
        for place in data.get("places", []):
            loc = place.get("location") or {}
            display_name = (place.get("displayName") or {}).get("text")
            external_place_id = place.get("id")
            if not external_place_id or not display_name:
                continue

            phone = place.get("internationalPhoneNumber") or place.get("nationalPhoneNumber")
            website = place.get("websiteUri")
            types = place.get("types")
            photo_names: list[str] = []
            for p in place.get("photos") or []:
                if isinstance(p, dict) and isinstance(p.get("name"), str) and p.get("name"):
                    photo_names.append(p["name"])
            results.append(
                PlacesRestaurant(
                    name=display_name or "",
                    address=place.get("formattedAddress"),
                    latitude=loc.get("latitude"),
                    longitude=loc.get("longitude"),
                    rating=place.get("rating"),
                    external_place_id=external_place_id,
                    phone=phone,
                    website=website,
                    types=types,
                    photo_names=photo_names or None,
                )
            )

        return results, next_page_token

    async def search_nearby(
        self,
        *,
        latitude: float,
        longitude: float,
        radius_m: float,
        included_type: str | None = "restaurant",
        included_types: list[str] | None = None,
        max_result_count: int = 20,
        page_token: str | None = None,
        language_code: str | None = "ru",
        region_code: str | None = "KZ",
    ) -> tuple[list[PlacesRestaurant], str | None]:
        """Places API Nearby Search (places:searchNearby).

        Useful for grid/radius scans where text search only returns a small top slice.
        """

        if not self.api_key:
            raise RuntimeError("GOOGLE_PLACES_API_KEY is not set")

        url = "https://places.googleapis.com/v1/places:searchNearby"
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.location,places.rating,places.internationalPhoneNumber,places.nationalPhoneNumber,places.websiteUri,places.types,places.photos",
        }

        payload: dict = {
            "maxResultCount": max_result_count,
            "locationRestriction": {
                "circle": {
                    "center": {"latitude": latitude, "longitude": longitude},
                    "radius": float(radius_m),
                }
            },
        }

        resolved_types: list[str] = []
        if included_types:
            resolved_types = [t for t in included_types if isinstance(t, str) and t.strip()]
        elif included_type:
            resolved_types = [included_type]

        if resolved_types:
            payload["includedTypes"] = resolved_types
        if page_token:
            payload["pageToken"] = page_token
        if language_code:
            payload["languageCode"] = language_code
        if region_code:
            payload["regionCode"] = region_code

        async with httpx.AsyncClient(timeout=30) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
            except httpx.HTTPStatusError as e:
                body = ""
                try:
                    body = e.response.text
                except Exception:
                    body = ""
                raise RuntimeError(
                    f"Google Places API error (nearby): HTTP {e.response.status_code}. Body: {body[:2000]}"
                ) from e

            data = resp.json()

        next_page_token = data.get("nextPageToken")
        results: list[PlacesRestaurant] = []
        for place in data.get("places", []):
            loc = place.get("location") or {}
            display_name = (place.get("displayName") or {}).get("text")
            external_place_id = place.get("id")
            if not external_place_id or not display_name:
                continue

            phone = place.get("internationalPhoneNumber") or place.get("nationalPhoneNumber")
            website = place.get("websiteUri")
            types = place.get("types")
            photo_names: list[str] = []
            for p in place.get("photos") or []:
                if isinstance(p, dict) and isinstance(p.get("name"), str) and p.get("name"):
                    photo_names.append(p["name"])
            results.append(
                PlacesRestaurant(
                    name=display_name or "",
                    address=place.get("formattedAddress"),
                    latitude=loc.get("latitude"),
                    longitude=loc.get("longitude"),
                    rating=place.get("rating"),
                    external_place_id=external_place_id,
                    phone=phone,
                    website=website,
                    types=types,
                    photo_names=photo_names or None,
                )
            )

        return results, next_page_token

    async def search_nearby_all_pages(
        self,
        *,
        latitude: float,
        longitude: float,
        radius_m: float,
        included_type: str | None = "restaurant",
        included_types: list[str] | None = None,
        max_pages: int = 3,
        per_page: int = 20,
        language_code: str | None = "ru",
        region_code: str | None = "KZ",
    ) -> list[PlacesRestaurant]:
        all_items: list[PlacesRestaurant] = []
        page_token: str | None = None

        for page_index in range(max_pages):
            items, next_token = await self.search_nearby(
                latitude=latitude,
                longitude=longitude,
                radius_m=radius_m,
                included_type=included_type,
                included_types=included_types,
                max_result_count=per_page,
                page_token=page_token,
                language_code=language_code,
                region_code=region_code,
            )
            all_items.extend(items)

            if not next_token:
                break
            page_token = next_token
            if page_index < max_pages - 1:
                await asyncio.sleep(2.0)

        return all_items

    async def search_restaurants_all_pages(
        self,
        query: str,
        *,
        included_type: str | None = "restaurant",
        location_bias: dict | None = None,
        max_pages: int = 3,
        per_page: int = 20,
        language_code: str | None = "ru",
        region_code: str | None = "KZ",
    ) -> list[PlacesRestaurant]:
        """Собирает несколько страниц результатов (nextPageToken).

        В Places API nextPageToken может быть валиден не мгновенно, поэтому ждём немного.
        """

        all_items: list[PlacesRestaurant] = []
        page_token: str | None = None

        for page_index in range(max_pages):
            items, next_token = await self.search_restaurants(
                query,
                included_type=included_type,
                location_bias=location_bias,
                max_result_count=per_page,
                page_token=page_token,
                language_code=language_code,
                region_code=region_code,
            )
            all_items.extend(items)

            if not next_token:
                break

            page_token = next_token
            if page_index < max_pages - 1:
                await asyncio.sleep(2.0)

        return all_items
