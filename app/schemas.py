"""Pydantic request/response schemas (the API contract)."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


# --- Catalog ------------------------------------------------------------------
class ProductBase(BaseModel):
    name: str
    category: str = "general"
    unit: str = "unit"


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class StoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    chain: str
    address: str
    latitude: float
    longitude: float


class DealOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    store_id: int
    product_id: int
    price: float
    unit: str
    valid_from: date
    valid_to: date
    source: str


# --- Pantry -------------------------------------------------------------------
class PantryItemCreate(BaseModel):
    product_id: int
    quantity: float = Field(ge=0)
    daily_consumption_rate: float = Field(ge=0)


class PantryItemUpdate(BaseModel):
    quantity: float | None = Field(default=None, ge=0)
    daily_consumption_rate: float | None = Field(default=None, ge=0)


class PantryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    quantity: float
    daily_consumption_rate: float
    last_updated: datetime
    product: ProductOut


# --- Prediction ---------------------------------------------------------------
class RestockNeedOut(BaseModel):
    product_id: int
    product_name: str
    days_remaining: float
    quantity_needed: float
    unit: str


# --- Planning -----------------------------------------------------------------
class PlanLineItemOut(BaseModel):
    product_id: int
    product_name: str
    store_id: int
    store_name: str
    unit_price: float
    quantity: float
    subtotal: float


class UnavailableItemOut(BaseModel):
    product_id: int
    product_name: str
    reason: str


class ShoppingPlanOut(BaseModel):
    line_items: list[PlanLineItemOut]
    stores_visited: list[str]
    num_stops: int
    items_cost: float
    travel_penalty: float
    total_cost: float
    unavailable: list[UnavailableItemOut]
    strategy: str
