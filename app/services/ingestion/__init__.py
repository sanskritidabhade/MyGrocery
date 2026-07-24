"""Deal ingestion: pluggable providers that normalize flyers/websites."""

from .base import FlyerProvider, RawDeal
from .mock_provider import MockFlyerProvider

__all__ = ["FlyerProvider", "RawDeal", "MockFlyerProvider"]
