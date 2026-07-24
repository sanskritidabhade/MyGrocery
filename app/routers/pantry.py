"""CRUD for the household pantry inventory."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/pantry", tags=["pantry"])


def _get_item_or_404(db: Session, item_id: int) -> models.PantryItem:
    item = db.scalar(
        select(models.PantryItem)
        .options(joinedload(models.PantryItem.product))
        .where(models.PantryItem.id == item_id)
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pantry item {item_id} not found",
        )
    return item


@router.get("", response_model=list[schemas.PantryItemOut])
def list_pantry(db: Session = Depends(get_db)) -> list[models.PantryItem]:
    return list(
        db.scalars(select(models.PantryItem).options(joinedload(models.PantryItem.product))).all()
    )


@router.post("", response_model=schemas.PantryItemOut, status_code=status.HTTP_201_CREATED)
def add_pantry_item(
    payload: schemas.PantryItemCreate, db: Session = Depends(get_db)
) -> models.PantryItem:
    product = db.get(models.Product, payload.product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product {payload.product_id} not found",
        )
    item = models.PantryItem(**payload.model_dump())
    db.add(item)
    db.commit()
    return _get_item_or_404(db, item.id)


@router.patch("/{item_id}", response_model=schemas.PantryItemOut)
def update_pantry_item(
    item_id: int,
    payload: schemas.PantryItemUpdate,
    db: Session = Depends(get_db),
) -> models.PantryItem:
    item = _get_item_or_404(db, item_id)
    for field_name, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field_name, value)
    db.commit()
    return _get_item_or_404(db, item_id)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_pantry_item(item_id: int, db: Session = Depends(get_db)) -> Response:
    item = _get_item_or_404(db, item_id)
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
