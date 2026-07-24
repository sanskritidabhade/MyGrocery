"""Depletion forecaster.

The MVP models each pantry item as a constant-rate depletion process:

    days_remaining = quantity / daily_consumption_rate

An item is flagged for restock when ``days_remaining`` falls within the horizon.
The recommended purchase quantity tops the item back up to cover one restock
cycle. This is deliberately simple and fully deterministic so it is easy to
test and reason about; the roadmap replaces it with a learned model that infers
consumption rates from purchase history (see docs/ROADMAP.md).

The functions here operate on plain dataclasses rather than ORM objects so the
core logic stays free of database and framework dependencies (ports & adapters).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ConsumptionRecord:
    """Framework-free view of a pantry item used as forecaster input."""

    product_id: int
    product_name: str
    unit: str
    quantity: float
    daily_consumption_rate: float


@dataclass(frozen=True)
class RestockNeed:
    product_id: int
    product_name: str
    days_remaining: float
    quantity_needed: float
    unit: str


def predict_restock_needs(
    records: list[ConsumptionRecord],
    horizon_days: int,
    cycle_days: int,
) -> list[RestockNeed]:
    """Return the items that will run out within ``horizon_days``.

    Args:
        records: current pantry inventory with consumption estimates.
        horizon_days: flag items projected to deplete within this many days.
        cycle_days: buy enough to cover this many days of consumption.

    Results are sorted most-urgent first (fewest days remaining).
    """
    needs: list[RestockNeed] = []
    for record in records:
        rate = record.daily_consumption_rate
        if rate <= 0:
            # Non-consumed / untracked item; never auto-flagged.
            continue

        days_remaining = record.quantity / rate
        if days_remaining > horizon_days:
            continue

        target_quantity = rate * cycle_days
        shortfall = target_quantity - record.quantity
        # Always buy at least a cycle's worth if we've already run dry.
        quantity_needed = shortfall if shortfall > 0 else target_quantity
        # Groceries are bought in whole units; round up so we never under-buy.
        quantity_needed = float(math.ceil(quantity_needed))

        needs.append(
            RestockNeed(
                product_id=record.product_id,
                product_name=record.product_name,
                days_remaining=round(days_remaining, 2),
                quantity_needed=quantity_needed,
                unit=record.unit,
            )
        )

    needs.sort(key=lambda n: n.days_remaining)
    return needs
