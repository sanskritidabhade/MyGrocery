"""Ingestion pipeline: persist normalized deals from providers into the DB.

Resolves each ``RawDeal``'s natural keys (store name, product name) to
``Store`` / ``Product`` rows, creating them on first sight, then upserts the
``Deal``. Idempotent per (store, product, source): re-running refreshes prices
rather than duplicating rows.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models
from .ingestion.base import FlyerProvider, RawDeal


def _get_or_create_store(db: Session, raw: RawDeal) -> models.Store:
    store = db.scalar(select(models.Store).where(models.Store.name == raw.store_name))
    if store is None:
        store = models.Store(
            name=raw.store_name,
            chain=raw.store_chain,
            address=raw.store_address,
            latitude=raw.store_latitude,
            longitude=raw.store_longitude,
        )
        db.add(store)
        db.flush()
    return store


def _get_or_create_product(db: Session, raw: RawDeal) -> models.Product:
    product = db.scalar(select(models.Product).where(models.Product.name == raw.product_name))
    if product is None:
        product = models.Product(name=raw.product_name, category=raw.category, unit=raw.unit)
        db.add(product)
        db.flush()
    return product


def ingest_deals(db: Session, raw_deals: list[RawDeal]) -> int:
    """Persist a batch of raw deals. Returns the number of deals written."""
    written = 0
    for raw in raw_deals:
        store = _get_or_create_store(db, raw)
        product = _get_or_create_product(db, raw)

        deal = db.scalar(
            select(models.Deal).where(
                models.Deal.store_id == store.id,
                models.Deal.product_id == product.id,
                models.Deal.source == raw.source,
            )
        )
        if deal is None:
            deal = models.Deal(store_id=store.id, product_id=product.id)
            db.add(deal)

        deal.price = raw.price
        deal.unit = raw.unit
        deal.valid_from = raw.valid_from
        deal.valid_to = raw.valid_to
        deal.source = raw.source
        written += 1

    db.commit()
    return written


def run_providers(db: Session, providers: list[FlyerProvider], city: str) -> int:
    """Fetch from every provider and ingest the combined result."""
    all_raw: list[RawDeal] = []
    for provider in providers:
        all_raw.extend(provider.fetch_deals(city))
    return ingest_deals(db, all_raw)
