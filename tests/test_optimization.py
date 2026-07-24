"""Unit tests for the shopping-plan optimizer."""

from __future__ import annotations

from app.services.optimization import DealOffer, PurchaseNeed, optimize_plan


def _need(pid: int, name: str, qty: float = 1.0) -> PurchaseNeed:
    return PurchaseNeed(product_id=pid, product_name=name, quantity=qty)


def test_zero_penalty_buys_globally_cheapest():
    needs = [_need(1, "Milk"), _need(2, "Eggs")]
    offers = [
        DealOffer(10, "A", 1, 3.00),
        DealOffer(11, "B", 1, 2.50),  # cheapest milk
        DealOffer(10, "A", 2, 2.00),  # cheapest eggs
        DealOffer(11, "B", 2, 2.80),
    ]
    plan = optimize_plan(needs, offers, travel_penalty=0.0)
    # With no penalty, it visits both stores to grab each item cheapest.
    assert plan.num_stops == 2
    assert plan.items_cost == 4.50  # 2.50 + 2.00
    prices = {li.product_name: li.unit_price for li in plan.line_items}
    assert prices == {"Milk": 2.50, "Eggs": 2.00}


def test_high_penalty_consolidates_to_one_store():
    needs = [_need(1, "Milk"), _need(2, "Eggs")]
    offers = [
        DealOffer(10, "A", 1, 3.00),
        DealOffer(11, "B", 1, 2.50),
        DealOffer(10, "A", 2, 2.00),
        DealOffer(11, "B", 2, 2.80),
    ]
    # A large penalty makes a second stop not worth the 0.50+0.80 spread.
    plan = optimize_plan(needs, offers, travel_penalty=50.0)
    assert plan.num_stops == 1
    # Cheapest single store: A = 3.00+2.00 = 5.00 vs B = 2.50+2.80 = 5.30.
    assert plan.stores_visited == ["A"]
    assert plan.items_cost == 5.00


def test_penalty_tips_the_tradeoff():
    # Store A has both items at 5.00 total. Store B has milk 1.00 cheaper.
    # Splitting saves 1.00 on items but adds one stop.
    needs = [_need(1, "Milk"), _need(2, "Eggs")]
    offers = [
        DealOffer(10, "A", 1, 3.00),
        DealOffer(10, "A", 2, 2.00),
        DealOffer(11, "B", 1, 2.00),  # 1.00 cheaper milk
    ]
    # Penalty below the 1.00 saving -> split (2 stops).
    cheap = optimize_plan(needs, offers, travel_penalty=0.5)
    assert cheap.num_stops == 2
    # Penalty above the 1.00 saving -> stay at A (1 stop).
    expensive = optimize_plan(needs, offers, travel_penalty=1.5)
    assert expensive.num_stops == 1
    assert expensive.stores_visited == ["A"]


def test_unavailable_products_reported_not_dropped_silently():
    needs = [_need(1, "Milk"), _need(2, "Truffles")]
    offers = [DealOffer(10, "A", 1, 3.00)]  # no truffles anywhere
    plan = optimize_plan(needs, offers, travel_penalty=1.0)
    assert [u.product_name for u in plan.unavailable] == ["Truffles"]
    assert [li.product_name for li in plan.line_items] == ["Milk"]


def test_quantity_scales_subtotal():
    needs = [_need(1, "Milk", qty=3)]
    offers = [DealOffer(10, "A", 1, 2.00)]
    plan = optimize_plan(needs, offers, travel_penalty=0.0)
    assert plan.line_items[0].subtotal == 6.00
    assert plan.items_cost == 6.00


def test_greedy_is_a_valid_upper_bound_on_exact():
    # The greedy heuristic (used as a fallback above the exact store limit) is
    # never cheaper than the exact optimum, and always returns a complete,
    # feasible plan. It may be strictly worse on some instances — that is the
    # accepted tradeoff for polynomial runtime at scale.
    needs = [_need(1, "Milk"), _need(2, "Eggs"), _need(3, "Bread")]
    offers = [
        DealOffer(10, "A", 1, 3.00),
        DealOffer(10, "A", 2, 2.00),
        DealOffer(10, "A", 3, 2.50),
        DealOffer(11, "B", 1, 2.50),
        DealOffer(11, "B", 2, 2.80),
        DealOffer(12, "C", 3, 1.99),
    ]
    exact = optimize_plan(needs, offers, travel_penalty=2.0, exact_store_limit=15)
    greedy = optimize_plan(needs, offers, travel_penalty=2.0, exact_store_limit=0)
    assert exact.strategy == "exact"
    assert greedy.strategy == "greedy"
    # Exact is provably optimal; greedy is an upper bound on it.
    assert greedy.total_cost >= exact.total_cost
    # Both plans purchase every requested product exactly once.
    for plan in (exact, greedy):
        assert {li.product_id for li in plan.line_items} == {1, 2, 3}
        assert plan.unavailable == []


def test_empty_needs_returns_empty_plan():
    plan = optimize_plan([], [], travel_penalty=1.0)
    assert plan.line_items == []
    assert plan.total_cost == 0.0
    assert plan.strategy == "none"
