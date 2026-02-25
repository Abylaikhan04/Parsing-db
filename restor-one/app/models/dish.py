from __future__ import annotations

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Original name as seen in menus (can vary by restaurant)
    name: Mapped[str] = mapped_column(Text, nullable=False)

    # Normalized name to deduplicate across restaurants
    normalized_name: Mapped[str] = mapped_column(String(512), nullable=False, index=True)

    menu_items = relationship(
        "RestaurantMenu",
        back_populates="dish",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
