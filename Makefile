.PHONY: help install dev seed run test lint format typecheck check docker-build docker-up clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	pip install -r requirements.txt

dev: ## Install runtime + dev dependencies
	pip install -r requirements-dev.txt

seed: ## Seed the database with demo deals and a sample pantry
	python -m scripts.seed_data

run: ## Run the API (http://localhost:8000/docs)
	uvicorn app.main:app --reload

test: ## Run the test suite
	pytest

lint: ## Lint with ruff
	ruff check .

format: ## Auto-format with ruff
	ruff format .

typecheck: ## Static type check with mypy
	mypy app

check: lint typecheck test ## Run lint + typecheck + tests (the CI gate)

docker-build: ## Build the container image
	docker build -t smartcart:latest .

docker-up: ## Run via docker compose
	docker compose up --build

clean: ## Remove local artifacts
	rm -f smartcart.db
	rm -rf .pytest_cache .mypy_cache .ruff_cache __pycache__
