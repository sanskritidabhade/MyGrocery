# Contributing

Thanks for your interest! This project values a clean, tested, well-documented
codebase over feature volume.

## Development setup

```bash
python -m venv .venv && source .venv/bin/activate
make dev          # install runtime + dev dependencies
make seed         # optional: demo data
make run          # start the API with reload
```

## The quality gate

Before opening a PR, run the exact checks CI runs:

```bash
make check        # ruff lint + ruff format check + mypy + pytest
```

- **Format:** `make format` (ruff) — keep the diff clean.
- **Types:** all of `app/` type-checks under mypy; keep it that way.
- **Tests:** add tests for any behavior you change. Domain logic goes in a
  unit test under `tests/` with no I/O; API behavior goes in an integration
  test using the `client` fixture.

## Architecture rules of thumb
- Domain logic under `app/services/*` must not import FastAPI or SQLAlchemy —
  take and return plain dataclasses. Persistence/HTTP live at the edges.
- Add new deal sources by implementing the `FlyerProvider` interface; don't
  couple the optimizer or API to a specific source.
- Prefer small, single-responsibility modules with docstrings that explain *why*.

## Branching & commits
- Branch off `main`: `feature/<short-name>` or `fix/<short-name>`.
- Write imperative, descriptive commit messages ("Add greedy fallback to
  optimizer", not "changes").
- Keep PRs focused and small; update docs alongside code.
- `main` must always be green and deployable.

## Definition of Done
Code + tests written, `make check` green locally, CI green, docs updated.
