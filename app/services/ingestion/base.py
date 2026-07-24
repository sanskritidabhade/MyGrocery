"""Ingestion provider interface (Strategy pattern).

"Search every flyer and website in my city" is an open-ended integration
surface: grocery chains publish deals as PDFs, HTML pages, JSON APIs, or
third-party flyer aggregators. Rather than couple the app to any one source,
every source implements the ``FlyerProvider`` protocol and yields normalized
``RawDeal`` records. New sources (a scraper, an API client, an OCR pipeline)
drop in without touching the optimizer or the API.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class RawDeal:
    """A normalized deal emitted by a provider, before it is persisted.

    ``store_name`` and ``product_name`` are natural keys; the ingestion pipeline
    resolves or creates the corresponding ``Store`` / ``Product`` rows.
    """

    store_name: str
    product_name: str
    price: float
    unit: str
    valid_from: date
    valid_to: date
    source: str
    category: str = "general"
    store_chain: str = ""
    store_address: str = ""
    store_latitude: float = 0.0
    store_longitude: float = 0.0


@runtime_checkable
class FlyerProvider(Protocol):
    """A source of deals (a flyer, website, or API) for a given city."""

    name: str

    def fetch_deals(self, city: str) -> list[RawDeal]:
        """Return the current deals this provider knows about for ``city``."""
        ...
