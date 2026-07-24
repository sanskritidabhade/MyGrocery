"""SQLAlchemy ORM models.

The MVP is single-household (no auth). ``PantryItem`` therefore represents the
current user's inventory directly. Multi-tenancy is a planned extension — see
docs/ROADMAP.md.
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    chain: Mapped[str] = mapped_column(String(120), default="")
    address: Mapped[str] = mapped_column(String(255), default="")
    latitude: Mapped[float] = mapped_column(Float, default=0.0)
    longitude: Mapped[float] = mapped_column(Float, default=0.0)

    deals: Mapped[list[Deal]] = relationship(back_populates="store", cascade="all, delete-orphan")


class Product(Base):
    """A canonical catalog item (e.g. "Milk 2%"), independent of any store."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    category: Mapped[str] = mapped_column(String(80), default="general")
    unit: Mapped[str] = mapped_column(String(40), default="unit")


class PantryItem(Base):
    """A product the household keeps in stock, with a consumption estimate."""

    __tablename__ = "pantry_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[float] = mapped_column(Float, default=0.0)
    # Units consumed per day; drives the depletion forecast.
    daily_consumption_rate: Mapped[float] = mapped_column(Float, default=0.0)
    last_updated: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    product: Mapped[Product] = relationship()


class Deal(Base):
    """A price offer for a product at a store, valid within a date window."""

    __tablename__ = "deals"

    id: Mapped[int] = mapped_column(primary_key=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    price: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(40), default="unit")
    valid_from: Mapped[date] = mapped_column(Date, default=date.today)
    valid_to: Mapped[date] = mapped_column(Date, default=date.today)
    source: Mapped[str] = mapped_column(String(120), default="seed")

    store: Mapped[Store] = relationship(back_populates="deals")
    product: Mapped[Product] = relationship()
