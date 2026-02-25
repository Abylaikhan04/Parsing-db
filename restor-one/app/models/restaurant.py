from __future__ import annotations

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(String(128), nullable=True)

    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    rating: Mapped[float | None] = mapped_column(Float, nullable=True)

    external_place_id: Mapped[str | None] = mapped_column(String(128), nullable=True, unique=True)

    menu_items = relationship(
        "RestaurantMenu",
        back_populates="restaurant",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
