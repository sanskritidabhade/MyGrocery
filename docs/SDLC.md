# Software Development Lifecycle (SDLC)

This document maps SmartCart to the phases of a standard SDLC, and points at the
concrete artifact in this repo that represents each phase. The goal is to show
not just *code*, but a disciplined process around it.

## 1. Requirements & analysis
- **Artifact:** [PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md)
- The one-sentence source idea is decomposed into three sub-problems
  (forecasting, integration, optimization), each with functional and
  non-functional requirements and explicit non-goals to bound scope.

## 2. Design
- **Artifacts:** [ARCHITECTURE.md](ARCHITECTURE.md), [API.md](API.md)
- Ports-and-adapters structure, an explicit data model, the optimization
  objective written as a formula, and a table of design decisions with their
  tradeoffs. The API contract is designed up front as Pydantic schemas.

## 3. Implementation
- **Artifact:** `app/` (+ `scripts/seed_data.py`)
- Domain logic is framework-free and lives under `app/services`; adapters
  (routers, ORM) live at the edges. Small, single-responsibility modules with
  docstrings that explain *why*, not just *what*.

## 4. Testing / verification
- **Artifact:** `tests/` + [testing strategy below]
- Two layers: fast **unit tests** for each domain service (no I/O), and
  **integration tests** that exercise the real HTTP API against an in-memory
  database. Tests assert *properties* (greedy ≤ exact, penalty never increases
  stops), not just happy paths.

## 5. Integration & continuous delivery
- **Artifact:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
- Every push/PR runs lint → format-check → type-check → tests on Python 3.11 &
  3.12, then builds the Docker image and smoke-tests a running container's
  `/health`. The `make check` target reproduces the gate locally.

## 6. Deployment
- **Artifacts:** `Dockerfile`, `docker-compose.yml`
- A slim, non-root container with a `HEALTHCHECK`. `docker compose up` yields a
  running service with a persistent volume. Config is entirely environment-driven
  (12-factor), so the same image runs in any environment.

## 7. Maintenance & evolution
- **Artifact:** [ROADMAP.md](ROADMAP.md)
- A phased plan from MVP to production, plus a decisions/tradeoffs table in the
  architecture doc so future contributors understand *why* things are the way
  they are.

---

## Testing strategy

| Layer | Location | What it proves | Speed |
|---|---|---|---|
| Unit — prediction | `tests/test_prediction.py` | Depletion math, horizon boundary, round-up, ordering | ⚡ instant |
| Unit — optimization | `tests/test_optimization.py` | Cost/stops tradeoff, exact optimality, greedy upper-bound, unavailable handling | ⚡ instant |
| Integration — API | `tests/test_api.py` | CRUD, validation (404s), end-to-end `/plan`, penalty behavior | ⚡ fast (in-memory DB) |

Principles:
- **Test behavior, not implementation** — assertions describe outcomes a user
  cares about (fewer stops, no under-buying).
- **Isolation** — each test gets a fresh in-memory database via fixtures.
- **Determinism** — the mock provider and forecaster are fully deterministic, so
  there are no flaky tests.

## Branching & release
See [CONTRIBUTING.md](../CONTRIBUTING.md). Short-lived feature branches → PR →
green CI → merge to `main`. `main` is always deployable.

## Definition of Done
A change is done when: code + tests are written, `make check` passes locally,
CI is green, and relevant docs are updated.
