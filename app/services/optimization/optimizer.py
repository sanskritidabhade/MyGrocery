"""The shopping-plan optimizer.

Problem
-------
Given a set of products to buy (each with a quantity) and a set of stores that
each offer some products at some price, choose which store to buy each product
from so as to minimize:

    total_cost = sum(unit_price * quantity for every purchase)
               + travel_penalty * (number of distinct stores visited)

The ``travel_penalty`` term is what makes this "best deals per *fewest stops*":
it is the shopper's willingness-to-pay to avoid one extra store. With a penalty
of 0 the optimizer buys every item at its globally cheapest store (maximum
stops); as the penalty grows it consolidates purchases into fewer stores even
at a slightly higher item cost.

This is a variant of the *uncapacitated facility location* / *weighted set
cover* family and is NP-hard in general. Two strategies are used:

* ``exact`` — enumerate every non-empty subset of stores (2^S). For each
  feasible subset, each product is assigned to its cheapest store within the
  subset, which is provably optimal *given* that store set. Exact and simple;
  used while the number of distinct candidate stores is small (a realistic
  "shop my city this week" instance rarely exceeds ~15 stores).

* ``greedy`` — start from the globally cheapest assignment, then repeatedly drop
  a store whenever reassigning its items to already-visited stores costs less
  than the travel penalty it saves (local search). Runs in polynomial time and
  is used as a fallback above the exact threshold.

All inputs and outputs are plain dataclasses; this module has no database or
web-framework dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations


@dataclass(frozen=True)
class PurchaseNeed:
    product_id: int
    product_name: str
    quantity: float
    unit: str = "unit"


@dataclass(frozen=True)
class DealOffer:
    store_id: int
    store_name: str
    product_id: int
    price: float


@dataclass(frozen=True)
class PlanLineItem:
    product_id: int
    product_name: str
    store_id: int
    store_name: str
    unit_price: float
    quantity: float

    @property
    def subtotal(self) -> float:
        return round(self.unit_price * self.quantity, 2)


@dataclass(frozen=True)
class UnavailableItem:
    product_id: int
    product_name: str
    reason: str = "no deal found at any store"


@dataclass
class ShoppingPlan:
    line_items: list[PlanLineItem] = field(default_factory=list)
    unavailable: list[UnavailableItem] = field(default_factory=list)
    travel_penalty: float = 0.0
    strategy: str = "exact"

    @property
    def stores_visited(self) -> list[str]:
        # Preserve first-seen order for stable, human-friendly output.
        seen: dict[int, str] = {}
        for item in self.line_items:
            seen.setdefault(item.store_id, item.store_name)
        return list(seen.values())

    @property
    def num_stops(self) -> int:
        return len({item.store_id for item in self.line_items})

    @property
    def items_cost(self) -> float:
        return round(sum(item.subtotal for item in self.line_items), 2)

    @property
    def total_cost(self) -> float:
        return round(self.items_cost + self.travel_penalty * self.num_stops, 2)


# --- Internal helpers ---------------------------------------------------------
# For each product: {store_id: (unit_price, store_name)} keeping the cheapest.
_PriceTable = dict[int, dict[int, tuple[float, str]]]


def _build_price_table(offers: list[DealOffer]) -> _PriceTable:
    table: _PriceTable = {}
    for offer in offers:
        by_store = table.setdefault(offer.product_id, {})
        existing = by_store.get(offer.store_id)
        if existing is None or offer.price < existing[0]:
            by_store[offer.store_id] = (offer.price, offer.store_name)
    return table


def _assign_within_stores(
    needs: list[PurchaseNeed],
    price_table: _PriceTable,
    allowed_stores: set[int] | None,
) -> tuple[list[PlanLineItem], float]:
    """Assign each need to its cheapest allowed store. Returns (items, cost).

    Assumes every need is coverable by ``allowed_stores`` (callers guarantee it).
    """
    line_items: list[PlanLineItem] = []
    total = 0.0
    for need in needs:
        offers = price_table[need.product_id]
        candidates = (
            offers.items()
            if allowed_stores is None
            else ((s, v) for s, v in offers.items() if s in allowed_stores)
        )
        store_id, (price, store_name) = min(candidates, key=lambda kv: kv[1][0])
        line_items.append(
            PlanLineItem(
                product_id=need.product_id,
                product_name=need.product_name,
                store_id=store_id,
                store_name=store_name,
                unit_price=price,
                quantity=need.quantity,
            )
        )
        total += price * need.quantity
    return line_items, total


def _optimize_exact(
    needs: list[PurchaseNeed],
    price_table: _PriceTable,
    store_ids: list[int],
    travel_penalty: float,
) -> list[PlanLineItem]:
    """Enumerate store subsets; return the assignment with minimum total cost."""
    best_items: list[PlanLineItem] = []
    best_cost = float("inf")

    for size in range(1, len(store_ids) + 1):
        for subset in combinations(store_ids, size):
            allowed = set(subset)
            # Feasible only if every product is offered somewhere in the subset.
            if any(allowed.isdisjoint(price_table[need.product_id]) for need in needs):
                continue
            items, items_cost = _assign_within_stores(needs, price_table, allowed)
            # Only stores actually used incur the travel penalty.
            used = len({i.store_id for i in items})
            total = items_cost + travel_penalty * used
            if total < best_cost:
                best_cost = total
                best_items = items

    return best_items


def _optimize_greedy(
    needs: list[PurchaseNeed],
    price_table: _PriceTable,
    travel_penalty: float,
) -> list[PlanLineItem]:
    """Cheapest-per-item assignment, then drop stores while it pays off."""
    items, _ = _assign_within_stores(needs, price_table, allowed_stores=None)

    improved = True
    while improved:
        improved = False
        used_stores = {i.store_id for i in items}
        if len(used_stores) <= 1:
            break

        for store_id in list(used_stores):
            others = used_stores - {store_id}
            here = [i for i in items if i.store_id == store_id]

            # Cost of reassigning this store's items to the cheapest other
            # *already-visited* store, if all are available there.
            reassigned: list[PlanLineItem] = []
            feasible = True
            added_item_cost = 0.0
            for item in here:
                offers = price_table[item.product_id]
                candidates = [(s, offers[s]) for s in others if s in offers]
                if not candidates:
                    feasible = False
                    break
                s_id, (price, s_name) = min(candidates, key=lambda kv: kv[1][0])
                reassigned.append(
                    PlanLineItem(
                        product_id=item.product_id,
                        product_name=item.product_name,
                        store_id=s_id,
                        store_name=s_name,
                        unit_price=price,
                        quantity=item.quantity,
                    )
                )
                added_item_cost += price * item.quantity

            if not feasible:
                continue

            removed_item_cost = sum(i.unit_price * i.quantity for i in here)
            # Dropping the store saves one travel penalty but may raise item cost.
            if (added_item_cost - removed_item_cost) < travel_penalty:
                items = [i for i in items if i.store_id != store_id] + reassigned
                improved = True
                break  # recompute used_stores from scratch

    return items


def optimize_plan(
    needs: list[PurchaseNeed],
    offers: list[DealOffer],
    travel_penalty: float,
    exact_store_limit: int = 15,
) -> ShoppingPlan:
    """Compute the cheapest shopping plan balancing item cost against stops.

    Args:
        needs: products (with quantities) to buy.
        offers: available deals across all stores.
        travel_penalty: cost, in the same currency as prices, of one store stop.
        exact_store_limit: use exact enumeration up to this many distinct stores,
            otherwise fall back to the greedy heuristic.
    """
    price_table = _build_price_table(offers)

    coverable: list[PurchaseNeed] = []
    plan = ShoppingPlan(travel_penalty=travel_penalty)
    for need in needs:
        if price_table.get(need.product_id):
            coverable.append(need)
        else:
            plan.unavailable.append(UnavailableItem(need.product_id, need.product_name))

    if not coverable:
        plan.strategy = "none"
        return plan

    store_ids = sorted({s for offers in price_table.values() for s in offers})

    if len(store_ids) <= exact_store_limit:
        plan.line_items = _optimize_exact(coverable, price_table, store_ids, travel_penalty)
        plan.strategy = "exact"
    else:
        plan.line_items = _optimize_greedy(coverable, price_table, travel_penalty)
        plan.strategy = "greedy"

    return plan
