# Architecture

SmartCart is a modular monolith with a clean separation between **framework-free
domain logic** and the **adapters** (HTTP, database) that surround it. This is
the ports-and-adapters (hexagonal) style: the interesting logic doesn't know it
lives inside a web app.

## Component overview

```
┌────────────────────────────────────────────────────────────────┐
│ Adapters (edges)                                                │
│                                                                 │
│   HTTP  ──▶ app/routers/*          DB ──▶ app/database.py       │
│            (FastAPI routers)              app/models.py (ORM)   │
│                                                                 │
├────────────────────────────────────────────────────────────────┤
│ Orchestration                                                   │
│   app/services/planning.py   (the one place that touches both   │
│   app/services/pipeline.py    the DB and the domain cores)      │
├────────────────────────────────────────────────────────────────┤
│ Domain cores (framework-free, pure dataclasses in & out)        │
│   prediction/   ingestion/   optimization/                      │
└────────────────────────────────────────────────────────────────┘
```

### Why this shape
- **Testability** — the domain cores are tested with plain function calls and no
  fixtures, database, or HTTP client. See `tests/test_prediction.py` and
  `tests/test_optimization.py`.
- **Replaceability** — SQLite → Postgres is a config change; FastAPI → a CLI or
  a queue worker reuses the exact same services.
- **Reasoning** — each core solves one problem and can be understood alone.

## Data model

```
Store 1 ──────< Deal >────── 1 Product
                              │
PantryItem >──────────────────┘
```

| Entity | Purpose | Key fields |
|---|---|---|
| `Product` | Canonical catalog item, store-independent | `name` (unique), `category`, `unit` |
| `Store` | A place to shop | `name`, `chain`, `address`, `lat`, `lng` |
| `Deal` | A price for a product at a store, valid in a date window | `price`, `valid_from/to`, `source` |
| `PantryItem` | Household inventory + consumption estimate | `quantity`, `daily_consumption_rate` |

`Product` is deliberately separated from `Deal` so the same "Milk 2%" can be
priced by many stores and matched across flyers — the natural-key resolution
happens in the ingestion pipeline.

## Request flow: `GET /plan`

```
1. Router (routers/planning.py) receives the request + query params.
2. planning.build_plan():
     a. forecast_needs()  → reads PantryItem rows, maps to ConsumptionRecords,
                             calls prediction.predict_restock_needs().
     b. _valid_offers_for() → queries Deals valid on the given date for the
                             needed products, maps to DealOffers.
     c. optimization.optimize_plan() → pure function, returns a ShoppingPlan.
3. Router serializes ShoppingPlan → ShoppingPlanOut (Pydantic).
```

Only step 2's `a` and `b` touch the database; the prediction and optimization
calls are pure.

## The optimization model (detail)

Decision: for each needed product, which store to buy it from.

Objective:
```
minimize   Σ_i  price(store(i), i) · qty(i)   +   penalty · |{ store(i) }|
```

- The first term is item cost.
- The second is the "fewest stops" pressure: a fixed cost per distinct store.

Two solvers, selected by candidate-store count (`exact_optimization_store_limit`,
default 15):

- **Exact (`_optimize_exact`)** — enumerate every non-empty store subset. For a
  fixed subset, assigning each product to its cheapest in-subset store is
  optimal, so the best subset gives the global optimum. Complexity `O(2^S · N)`.
  Fine for realistic instances; a household shops a handful of stores.
- **Greedy (`_optimize_greedy`)** — start at the globally cheapest assignment,
  then repeatedly drop a store when moving its items to already-visited stores
  costs less than the penalty saved. Complexity is polynomial; it returns a
  valid upper bound on the optimum (may be non-optimal — see the test
  `test_greedy_is_a_valid_upper_bound_on_exact`).

Products with no deal anywhere are never dropped silently — they're returned in
`unavailable` so the user knows.

## Configuration

All configuration is environment-driven via `app/config.py` (`SMARTCART_*`
variables), with defaults that run out of the box. `get_settings()` is
`lru_cache`d so settings are read once per process.

## Persistence & migrations

The MVP calls `Base.metadata.create_all()` on startup — simple and correct for a
fresh schema. Production uses managed migrations (Alembic) so schema changes are
versioned and reversible; see the [roadmap](ROADMAP.md).

## Key design decisions (and tradeoffs)

| Decision | Why | Tradeoff / when to revisit |
|---|---|---|
| Modular monolith, not microservices | One deployable, simplest thing that shows the design | Split ingestion into a worker once scraping is real |
| Exact optimizer by default | Provably optimal, trivial to trust, fast at real scale | Greedy/ILP needed if store count explodes |
| Domain cores take dataclasses, not ORM | Keeps logic pure and testable | A little mapping boilerplate in `planning.py` |
| SQLite for MVP | Zero setup, runs anywhere | Postgres for concurrency/production |
| Single-household, no auth | Focus on the algorithmic core | Multi-tenancy is a schema + auth addition |
