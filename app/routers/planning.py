"""The core endpoints: restock predictions and the optimized weekly plan."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..services import planning

router = APIRouter(tags=["planning"])


@router.get("/predictions/restock", response_model=list[schemas.RestockNeedOut])
def restock_predictions(
    horizon_days: int | None = Query(default=None, ge=1, le=90),
    cycle_days: int | None = Query(default=None, ge=1, le=180),
    db: Session = Depends(get_db),
) -> list[schemas.RestockNeedOut]:
    """Items projected to run out within the horizon, most urgent first."""
    needs = planning.forecast_needs(db, horizon_days=horizon_days, cycle_days=cycle_days)
    return [schemas.RestockNeedOut(**vars(n)) for n in needs]


@router.get("/plan", response_model=schemas.ShoppingPlanOut)
def weekly_plan(
    travel_penalty: float | None = Query(default=None, ge=0),
    horizon_days: int | None = Query(default=None, ge=1, le=90),
    cycle_days: int | None = Query(default=None, ge=1, le=180),
    db: Session = Depends(get_db),
) -> schemas.ShoppingPlanOut:
    """Forecast needs and return the cheapest plan balancing cost vs. stops."""
    plan = planning.build_plan(
        db,
        travel_penalty=travel_penalty,
        horizon_days=horizon_days,
        cycle_days=cycle_days,
    )
    return schemas.ShoppingPlanOut(
        line_items=[
            schemas.PlanLineItemOut(
                product_id=li.product_id,
                product_name=li.product_name,
                store_id=li.store_id,
                store_name=li.store_name,
                unit_price=li.unit_price,
                quantity=li.quantity,
                subtotal=li.subtotal,
            )
            for li in plan.line_items
        ],
        stores_visited=plan.stores_visited,
        num_stops=plan.num_stops,
        items_cost=plan.items_cost,
        travel_penalty=plan.travel_penalty,
        total_cost=plan.total_cost,
        unavailable=[
            schemas.UnavailableItemOut(
                product_id=u.product_id,
                product_name=u.product_name,
                reason=u.reason,
            )
            for u in plan.unavailable
        ],
        strategy=plan.strategy,
    )
