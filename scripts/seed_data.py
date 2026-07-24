"""Seed the database with demo deals and a sample pantry.

Run once to get a fully working, explorable instance:

    python -m scripts.seed_data

It ingests the mock flyer provider (stores, products, deals) and creates a
sample pantry where several items are about to run out — so ``GET /plan``
immediately returns a non-trivial optimized shopping list.
"""

from __future__ import annotations

from sqlalchemy import select

from app import models
from app.database import SessionLocal, init_db
from app.services.ingestion import MockFlyerProvider
from app.services.pipeline import run_providers

# product_name -> (quantity_on_hand, daily_consumption_rate)
# Low quantities + steady consumption => flagged for restock this week.
SAMPLE_PANTRY: dict[str, tuple[float, float]] = {
    "Milk 2%": (0.5, 0.4),  # ~1.25 days left
    "Eggs (dozen)": (2.0, 0.5),  # ~4 days left
    "Bread": (0.2, 0.3),  # ~0.7 days left
    "Coffee": (1.0, 0.2),  # ~5 days left
    "Rice (5lb)": (3.0, 0.1),  # ~30 days left -> NOT flagged
    "Bananas (lb)": (0.5, 1.0),  # ~0.5 days left
    "Chicken Breast (lb)": (0.5, 0.5),  # ~1 day left
}


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        deals_written = run_providers(db, [MockFlyerProvider()], city="demo-city")
        print(f"Ingested {deals_written} deals from providers.")

        created = 0
        for product_name, (quantity, rate) in SAMPLE_PANTRY.items():
            product = db.scalar(select(models.Product).where(models.Product.name == product_name))
            if product is None:
                print(f"  ! skipping pantry item '{product_name}' (no such product)")
                continue

            existing = db.scalar(
                select(models.PantryItem).where(models.PantryItem.product_id == product.id)
            )
            if existing is None:
                db.add(
                    models.PantryItem(
                        product_id=product.id,
                        quantity=quantity,
                        daily_consumption_rate=rate,
                    )
                )
                created += 1
            else:
                existing.quantity = quantity
                existing.daily_consumption_rate = rate

        db.commit()
        print(f"Seeded {created} pantry items.")
        print("Done. Start the API and open http://localhost:8000/docs")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
