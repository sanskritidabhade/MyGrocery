# Product Requirements Document (PRD)

## 1. Problem statement
Grocery shopping is repetitive and wasteful of both money and time. Shoppers
forget what they're low on until they're out, deals are scattered across many
stores' flyers and websites, and chasing the lowest price on every item means
visiting far too many stores. People need help deciding **what** to buy, **where**
to buy it, and **how to minimize trips** — automatically, every week.

## 2. Goals & non-goals

**Goals**
- Predict which staples a household will run out of soon.
- Aggregate current deals across many stores into one normalized view.
- Produce a weekly shopping plan that minimizes total cost while limiting the
  number of stores visited.
- Expose all of this through a clean, documented API.

**Non-goals (for the MVP)**
- Real-time scraping of live retailer sites (interface provided; concrete
  scrapers are future work).
- User accounts / multi-household support.
- Turn-by-turn routing or delivery integration.
- A polished consumer UI (the API + interactive docs are the surface).
- Generating a picture of the user as an astronaut. Explicitly out of scope. 🧑‍🚀

## 3. Users & primary use cases
- **The busy household shopper** — "Tell me what to buy this week and where, and
  don't make me drive all over town."
- **The budget optimizer** — "I'll happily make an extra stop if it saves real
  money; let me tune that tradeoff."

## 4. Functional requirements

| ID | Requirement | Status |
|----|-------------|--------|
| FR-1 | Track pantry items with quantity and consumption rate | ✅ MVP |
| FR-2 | Predict restock needs within a configurable horizon | ✅ MVP |
| FR-3 | Recommend purchase quantities that cover a restock cycle | ✅ MVP |
| FR-4 | Ingest deals from pluggable providers, normalized to a common model | ✅ MVP |
| FR-5 | Compute a cost-optimal plan trading item cost against stop count | ✅ MVP |
| FR-6 | Let the user tune the cost-vs-stops tradeoff per request | ✅ MVP |
| FR-7 | Report items with no available deal rather than dropping them | ✅ MVP |
| FR-8 | Learn consumption rates from purchase history | 🔜 Phase 2 |
| FR-9 | Real retailer scrapers / API integrations | 🔜 Phase 2 |
| FR-10 | User accounts & multi-household data isolation | 🔜 Phase 2 |
| FR-11 | Real drive-time/distance travel cost via a maps API | 🔜 Phase 3 |

## 5. Non-functional requirements
- **Correctness** — the optimizer must be provably optimal on realistic inputs;
  the forecaster must never recommend under-buying (round up).
- **Testability** — domain logic covered by fast, dependency-free unit tests.
- **Portability** — runs locally with one command and in a container with one
  command; no external services required for the MVP.
- **Maintainability** — linted, type-checked, documented; CI enforces the bar.
- **Observability** — a `/health` endpoint for readiness checks.
- **Performance** — a weekly plan for a realistic instance (≤15 stores, tens of
  items) computes in well under a second.

## 6. Success metrics (how we'd measure it in production)
- % of restock predictions the user accepts without editing (forecast quality).
- $ saved vs. buying everything at one default store (optimization value).
- Average stops per plan (trip-efficiency).
- API p95 latency for `GET /plan`.

## 7. Acceptance criteria (MVP — all met)
- `GET /predictions/restock` returns low items, most urgent first.
- `GET /plan` returns a complete plan; raising `travel_penalty` never increases
  the stop count and drives it toward the feasible minimum.
- Unavailable items are surfaced, not hidden.
- `make check` (lint + types + tests) passes; the Docker image builds and serves
  `/health`.
