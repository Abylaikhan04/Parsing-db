from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Optional so Step 1 (health-only API) can start without DB configured.
    # For Step 2+ set DATABASE_URL in .env.
    database_url: str | None = None
    google_places_api_key: str | None = None

    # Controls which features are enabled so you can follow Steps 1→6 without skipping.
    # 1: only /health
    # 2: DB startup ping (no models)
    # 3: Restaurant table auto-create (dev)
    # 4: enable /restaurants API
    # 5: create Dish + RestaurantMenu tables
    # 6: enable /menu endpoints and scripts end-to-end
    app_step: int = 6


settings = Settings()  # type: ignore[call-arg]
