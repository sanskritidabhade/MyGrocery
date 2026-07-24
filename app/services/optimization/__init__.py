"""Shopping-plan optimization: best deals per fewest stops."""

from .optimizer import (
    DealOffer,
    PlanLineItem,
    PurchaseNeed,
    ShoppingPlan,
    UnavailableItem,
    optimize_plan,
)

__all__ = [
    "DealOffer",
    "PlanLineItem",
    "PurchaseNeed",
    "ShoppingPlan",
    "UnavailableItem",
    "optimize_plan",
]
