# 🛒 SmartCart — the MyGrocery optimization engine

> **Anticipate what you're running low on, scan every flyer and website in your city for the best price, and get a weekly shopping list with the best deals in the fewest stops.**

SmartCart turns a chore into an optimization problem. It forecasts which staples
are about to run out, aggregates deals from every store, and computes the
cheapest way to buy everything — while respecting that nobody wants to drive to
six stores to save a dollar.

[![CI](https://github.com/sanskritidabhade/MyGrocery/actions/workflows/ci.yml/badge.svg)](https://github.com/sanskritidabhade/MyGrocery/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Why this project

It started as a tweet:

> *"I want AI to anticipate what groceries I'm running low on, search every flyer
> and website in my city to find the best price, and compile me a weekly list
> based on best deals per fewest stops."*

That single sentence hides three real computer-science problems, and SmartCart
implements one clean, tested vertical slice of each:

| The wish | The problem | SmartCart's solution |
|---|---|---|
| "anticipate what I'm running low on" | **Demand forecasting** | Consumption-depletion model (`services/prediction`) |
| "search every flyer and website" | **Data integration** | Pluggable provider interface + ingestion pipeline (`services/ingestion`) |
| "best deals per fewest stops" | **Combinatorial optimization** | Cost-vs-stops optimizer, exact + heuristic (`services/optimization`) |

The "fewest stops" clause is the interesting part: it's not just *find the
cheapest price for each item* — that would send you all over town. It's a
tradeoff between **item cost** and **number of store visits**, which SmartCart
models explicitly and solves.

> The tweet also said *"I do not want AI to make a picture of me if I were an
> astronaut."* SmartCart respects this deeply and contains zero astronaut-image
> functionality. 🧑‍🚀🚫

---

## Quickstart

```bash
# 1. Install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# 2. Seed demo data (4 stores, 17 deals, a sample pantry running low)
make seed        # or: python -m scripts.seed_data

# 3. Run the API
make run         # or: uvicorn app.main:app --reload

# 4. Open the interactive docs
open http://localhost:8000/docs
```

Or with Docker:

```bash
docker compose up --build      # API on http://localhost:8000
```

### See it work

```bash
# What am I about to run out of? (most urgent first)
curl localhost:8000/predictions/restock

# Compile my optimized weekly list
curl localhost:8000/plan

# I really hate driving — value each stop at $100
curl "localhost:8000/plan?travel_penalty=100"
```

Example `GET /plan` response (trimmed):

```json
{
  "line_items": [
    {"product_name": "Bananas (lb)", "store_name": "CornerBodega", "unit_price": 0.49, "quantity": 14, "subtotal": 6.86},
    {"product_name": "Milk 2%",      "store_name": "ValueGrocer",  "unit_price": 2.89, "quantity": 6,  "subtotal": 17.34}
  ],
  "stores_visited": ["CornerBodega", "ValueGrocer"],
  "num_stops": 2,
  "items_cost": 93.92,
  "travel_penalty": 6.0,
  "total_cost": 105.92,
  "strategy": "exact"
}
```

---

## How it works

```
                 ┌──────────────────────────────────────────────────────┐
                 │                    FastAPI (app/)                     │
                 │   /pantry   /predictions/restock   /plan   /deals     │
                 └───────────────┬──────────────────────┬───────────────┘
                                 │                      │
                     ┌───────────▼──────────┐  ┌────────▼───────────┐
   pantry inventory  │  Prediction service  │  │  Planning          │  optimized
   + consumption ───▶│  depletion forecast  │─▶│  orchestrator      │─▶ weekly list
   rates             └──────────────────────┘  └────────┬───────────┘
                                                         │
   flyers / websites ┌──────────────────────┐  ┌────────▼───────────┐
   (providers) ─────▶│  Ingestion pipeline  │─▶│  Optimization      │
                     │  normalize → persist │  │  cost vs. stops     │
                     └──────────────────────┘  └────────────────────┘
```

### 1. Prediction — *what am I low on?*
Each pantry item has a quantity and a daily consumption rate. `days_remaining =
quantity / rate`; anything projected to run out within the horizon (default 7
days) is flagged, with a recommended purchase quantity that covers one restock
cycle. Deterministic and fully unit-tested. → [`app/services/prediction`](app/services/prediction)

### 2. Ingestion — *what deals exist?*
"Every flyer and website" is an open-ended integration surface, so every source
implements a single `FlyerProvider` interface (Strategy pattern) and emits
normalized `RawDeal`s. A ship-ready `MockFlyerProvider` models a small city so
the whole system runs with zero external dependencies; real scrapers/API clients
drop in without touching anything downstream. → [`app/services/ingestion`](app/services/ingestion)

### 3. Optimization — *best deals, fewest stops?*
The core. Minimize:

```
total_cost = Σ(unit_price × quantity)  +  travel_penalty × (stores visited)
```

The `travel_penalty` is your willingness-to-pay to avoid an extra stop. At `0`
you buy every item at its globally cheapest store (many stops); as it grows the
plan consolidates into fewer stores. This is a weighted-set-cover / facility-
location variant (NP-hard), solved two ways:

- **Exact** — enumerate store subsets (`2^S`); optimal for realistic instances
  (a person shops a handful of stores, not fifty).
- **Greedy** — cheapest-per-item assignment + local-search store elimination;
  polynomial-time fallback above the store-count threshold.

→ [`app/services/optimization`](app/services/optimization)

---

## Project layout

```
app/
├── main.py                 # FastAPI app factory
├── config.py               # env-driven settings
├── database.py             # SQLAlchemy engine/session
├── models.py               # ORM models (Store, Product, PantryItem, Deal)
├── schemas.py              # Pydantic request/response contracts
├── routers/                # HTTP layer: health, catalog, pantry, planning
└── services/               # framework-free domain logic
    ├── prediction/         #   depletion forecaster
    ├── ingestion/          #   provider interface + mock provider
    ├── optimization/       #   the cost-vs-stops optimizer
    ├── pipeline.py         #   ingestion persistence
    └── planning.py         #   orchestrates prediction + optimization
scripts/seed_data.py        # one-command demo data
tests/                      # unit (services) + integration (API) tests
docs/                       # architecture, PRD, SDLC, roadmap, API
.github/workflows/ci.yml    # lint + type-check + test + docker build
Dockerfile, docker-compose.yml, Makefile
```

The domain services under `app/services` have **no database or web
dependencies** — they take and return plain dataclasses. Persistence and HTTP
live at the edges (ports & adapters). This is what makes the core logic trivial
to test and safe to reuse from a CLI, a worker, or a different framework.

---

## Development

```bash
make dev         # install runtime + dev deps
make check       # lint + type-check + tests (the exact CI gate)
make test        # pytest only
make lint        # ruff
make format      # ruff format
make typecheck   # mypy
```

Quality bar enforced in CI on Python 3.11 and 3.12:
- **ruff** — lint + format
- **mypy** — static types (the whole `app/` package type-checks clean)
- **pytest** — unit tests for each service + integration tests through the API
- **docker build** — image builds and passes a live `/health` smoke test

---

## Documentation

| Doc | What's in it |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, data model, request flow, design decisions |
| [docs/PRODUCT_REQUIREMENTS.md](docs/PRODUCT_REQUIREMENTS.md) | Problem, users, scope, functional & non-functional requirements |
| [docs/SDLC.md](docs/SDLC.md) | How this repo applies the software development lifecycle |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phased plan from MVP to production system |
| [docs/API.md](docs/API.md) | Endpoint reference |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Workflow, branching, commit conventions |

---

## Scope & honesty

This is an **MVP that runs end-to-end**, built to demonstrate system design,
clean architecture, testing, and CI/CD — not a finished commercial product.
Deliberately simplified for the MVP, with the production path documented in the
[roadmap](docs/ROADMAP.md):

- Real store scrapers are represented by a mock provider (the *interface* is the
  deliverable; concrete providers plug in behind it).
- Consumption rates are user-provided; a learned model that infers them from
  purchase history is Phase 2.
- Single-household, no auth; multi-tenancy and accounts are Phase 2.
- Geography/routing uses stop-count as the travel cost; real drive-time via a
  maps API is Phase 3.

## License

[MIT](LICENSE)
