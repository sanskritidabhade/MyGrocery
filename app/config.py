"""Application configuration.

Settings are read from environment variables (prefixed ``SMARTCART_``) with
sensible defaults so the app runs out of the box for local development.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SMARTCART_", extra="ignore")

    app_name: str = "SmartCart"
    environment: str = "development"
    database_url: str = "sqlite:///./smartcart.db"

    # Optimization defaults ----------------------------------------------------
    # How much a shopper "values" avoiding one extra store stop, expressed in the
    # same currency as prices. Higher = fewer stops preferred over marginal savings.
    default_travel_penalty: float = 6.0
    # Optimizer switches from exact subset enumeration to a greedy heuristic once
    # the number of distinct candidate stores exceeds this threshold.
    exact_optimization_store_limit: int = 15

    # Prediction defaults ------------------------------------------------------
    # An item is flagged for restock if it will run out within this many days.
    default_restock_horizon_days: int = 7
    # When restocking, buy enough to cover this many days of consumption.
    default_restock_cycle_days: int = 14


@lru_cache
def get_settings() -> Settings:
    return Settings()
