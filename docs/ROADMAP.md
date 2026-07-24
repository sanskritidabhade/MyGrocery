# Roadmap

A phased plan from the current MVP to a production-grade system. Each phase is
independently shippable and builds on the last.

## ✅ Phase 0 — MVP (this repo)
The end-to-end vertical slice, runnable and tested.
- Pantry CRUD + consumption-based restock prediction.
- Pluggable deal ingestion with a mock provider.
- Cost-vs-stops optimizer (exact + greedy).
- FastAPI service, Dockerized, CI (lint + types + tests + image build).

## 🔜 Phase 1 — Hardening & real persistence
Make it production-operable without new features.
- **Alembic migrations** replacing `create_all`.
- **Postgres** as the default in non-dev environments.
- Structured logging + request tracing; `/metrics` (Prometheus).
- Error-handling middleware and consistent error schema.
- Coverage reporting and a coverage gate in CI.

## 🔜 Phase 2 — Real data & real users
Turn the interfaces into product.
- **Concrete providers**: HTML/PDF flyer scrapers and retailer-API clients
  behind the existing `FlyerProvider` interface; scheduled ingestion (a worker +
  queue, e.g. Celery/RQ or a cron job).
- **Product matching**: fuzzy/embedding-based resolution so "Milk 2% 2L" from
  different retailers maps to one canonical product.
- **Learned consumption model**: infer `daily_consumption_rate` from purchase
  history instead of manual entry (replaces the static forecaster; the interface
  already isolates this).
- **Accounts & multi-tenancy**: auth (OAuth/JWT), per-household data isolation.

## 🔜 Phase 3 — Smarter optimization & UX
- **Real travel cost**: replace stop-count with drive-time/distance from the
  user's location via a maps API; optionally solve the store *ordering* (a small
  TSP) for the actual route.
- **ILP solver** (e.g. PuLP/OR-Tools) as an exact method that scales past the
  subset-enumeration limit, with the current solvers as fallbacks/benchmarks.
- **Budget & preference constraints**: dietary filters, brand preferences, store
  blocklists, hard budget caps.
- **Frontend**: a web/mobile client over the API; push notifications for "you're
  about to run out of X, and it's on sale at Y."

## 🔭 Phase 4 — Scale & intelligence
- Substitution suggestions ("store brand is 30% cheaper").
- Price-history tracking and "wait a week, this usually drops" signals.
- Multi-week planning and pantry-aware meal planning.
- A/B-tested recommendation quality; feedback loop from accepted vs. edited plans.

---

### Guiding principle
Every phase keeps the domain cores (`app/services`) framework-free, so new
data sources, models, and solvers plug in behind stable interfaces without
rewrites.
