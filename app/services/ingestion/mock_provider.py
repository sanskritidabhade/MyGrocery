"""A deterministic in-memory provider used for seeding, demos, and tests.

This stands in for real scrapers/API clients so the whole system is runnable
end-to-end with zero external dependencies. It models a small city with four
stores whose overlapping deals create a genuine cost-vs-stops tradeoff for the
optimizer to solve.
"""

from __future__ import annotations

from datetime import date, timedelta

from .base import RawDeal


class MockFlyerProvider:
    """Returns a fixed weekly flyer for a fictional city."""

    name = "mock-flyer"

    def fetch_deals(self, city: str) -> list[RawDeal]:  # noqa: ARG002
        today = date.today()
        valid_to = today + timedelta(days=7)

        # (store, product, price, category)
        rows: list[tuple[str, str, float, str]] = [
            ("FreshMart", "Milk 2%", 3.29, "dairy"),
            ("FreshMart", "Eggs (dozen)", 2.99, "dairy"),
            ("FreshMart", "Bread", 2.49, "bakery"),
            ("FreshMart", "Bananas (lb)", 0.59, "produce"),
            ("FreshMart", "Chicken Breast (lb)", 4.99, "meat"),
            ("ValueGrocer", "Milk 2%", 2.89, "dairy"),
            ("ValueGrocer", "Eggs (dozen)", 3.49, "dairy"),
            ("ValueGrocer", "Rice (5lb)", 6.99, "pantry"),
            ("ValueGrocer", "Coffee", 8.49, "pantry"),
            ("ValueGrocer", "Chicken Breast (lb)", 3.79, "meat"),
            ("CornerBodega", "Bread", 2.19, "bakery"),
            ("CornerBodega", "Bananas (lb)", 0.49, "produce"),
            ("CornerBodega", "Coffee", 9.99, "pantry"),
            ("BulkBarn", "Rice (5lb)", 5.49, "pantry"),
            ("BulkBarn", "Coffee", 7.29, "pantry"),
            ("BulkBarn", "Eggs (dozen)", 2.79, "dairy"),
            ("BulkBarn", "Milk 2%", 3.09, "dairy"),
        ]

        return [
            RawDeal(
                store_name=store,
                product_name=product,
                price=price,
                unit="unit",
                valid_from=today,
                valid_to=valid_to,
                source=self.name,
                category=category,
                store_chain=store,
            )
            for store, product, price, category in rows
        ]
