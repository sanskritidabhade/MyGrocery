"""Unit tests for the depletion forecaster."""

from __future__ import annotations

from app.services.prediction import ConsumptionRecord, predict_restock_needs


def _record(name: str, qty: float, rate: float) -> ConsumptionRecord:
    return ConsumptionRecord(
        product_id=hash(name) % 1000,
        product_name=name,
        unit="unit",
        quantity=qty,
        daily_consumption_rate=rate,
    )


def test_flags_item_within_horizon():
    # 2 units at 1/day -> 2 days remaining, inside a 7-day horizon.
    needs = predict_restock_needs([_record("Milk", 2, 1)], horizon_days=7, cycle_days=14)
    assert len(needs) == 1
    assert needs[0].product_name == "Milk"
    assert needs[0].days_remaining == 2.0


def test_does_not_flag_item_beyond_horizon():
    # 30 units at 1/day -> 30 days remaining, outside a 7-day horizon.
    needs = predict_restock_needs([_record("Rice", 30, 1)], horizon_days=7, cycle_days=14)
    assert needs == []


def test_ignores_non_consumed_items():
    needs = predict_restock_needs([_record("Salt", 0, 0)], horizon_days=7, cycle_days=14)
    assert needs == []


def test_recommended_quantity_tops_up_to_cycle():
    # 1 unit on hand, 1/day, cover 14 days -> need 13, rounded up.
    needs = predict_restock_needs([_record("Eggs", 1, 1)], horizon_days=7, cycle_days=14)
    assert needs[0].quantity_needed == 13.0


def test_quantity_rounds_up_to_whole_units():
    # shortfall of 6.4 units must round up to 7 so we never under-buy.
    needs = predict_restock_needs([_record("Bananas", 0.6, 0.5)], horizon_days=7, cycle_days=14)
    # target = 0.5 * 14 = 7.0; shortfall = 7.0 - 0.6 = 6.4 -> 7
    assert needs[0].quantity_needed == 7.0


def test_results_sorted_most_urgent_first():
    needs = predict_restock_needs(
        [_record("A", 5, 1), _record("B", 1, 1), _record("C", 3, 1)],
        horizon_days=7,
        cycle_days=14,
    )
    days = [n.days_remaining for n in needs]
    assert days == sorted(days)
    assert needs[0].product_name == "B"
