"""Planning orchestrator.

Bridges the database (ORM) and the pure domain services. Given the current
pantry and the currently-valid deals, it:

  1. forecasts restock needs (prediction service),
  2. gathers valid deal offers for those products (repository query),
  3. optimizes the shopping plan (optimization service).

This is the single place that touches both the DB and the domain cores, keeping
those cores free of persistence concerns.
"""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from .. import models
from ..config import get_settings
from .optimization import DealOffer, PurchaseNeed, ShoppingPlan, optimize_plan
from .prediction import ConsumptionRecord, RestockNeed, predict_restock_needs


def forecast_needs(
    db: Session,
    horizon_days: int | None = None,
    cycle_days: int | None = None,
) -> list[RestockNeed]:
    settings = get_settings()
    horizon = horizon_days if horizon_days is not None else settings.default_restock_horizon_days
    cycle = cycle_days if cycle_days is not None else settings.default_restock_cycle_days

    items = db.scalars(
        select(models.PantryItem).options(joinedload(models.PantryItem.product))
    ).all()
    records = [
        ConsumptionRecord(
            product_id=item.product_id,
            product_name=item.product.name,
            unit=item.product.unit,
            quantity=item.quantity,
            daily_consumption_rate=item.daily_consumption_rate,
        )
        for item in items
    ]
    return predict_restock_needs(records, horizon_days=horizon, cycle_days=cycle)


def _valid_offers_for(db: Session, product_ids: list[int], on_date: date) -> list[DealOffer]:
    if not product_ids:
        return []
    deals = db.scalars(
        select(models.Deal)
        .options(joinedload(models.Deal.store))
        .where(
            models.Deal.product_id.in_(product_ids),
            models.Deal.valid_from <= on_date,
            models.Deal.valid_to >= on_date,
        )
    ).all()
    return [
        DealOffer(
            store_id=deal.store_id,
            store_name=deal.store.name,
            product_id=deal.product_id,
            price=deal.price,
        )
        for deal in deals
    ]


def build_plan(
    db: Session,
    travel_penalty: float | None = None,
    horizon_days: int | None = None,
    cycle_days: int | None = None,
    on_date: date | None = None,
) -> ShoppingPlan:
    """Forecast needs and optimize the weekly shopping plan."""
    settings = get_settings()
    penalty = travel_penalty if travel_penalty is not None else settings.default_travel_penalty
    as_of = on_date or date.today()

    needs = forecast_needs(db, horizon_days=horizon_days, cycle_days=cycle_days)
    purchase_needs = [
        PurchaseNeed(
            product_id=n.product_id,
            product_name=n.product_name,
            quantity=n.quantity_needed,
            unit=n.unit,
        )
        for n in needs
    ]

    offers = _valid_offers_for(db, [n.product_id for n in purchase_needs], as_of)
    return optimize_plan(
        purchase_needs,
        offers,
        travel_penalty=penalty,
        exact_store_limit=settings.exact_optimization_store_limit,
    )
