"""Read access to catalog data: products, stores, and current deals."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["catalog"])


@router.get("/products", response_model=list[schemas.ProductOut])
def list_products(db: Session = Depends(get_db)) -> list[models.Product]:
    return list(db.scalars(select(models.Product).order_by(models.Product.name)).all())


@router.post(
    "/products",
    response_model=schemas.ProductOut,
    status_code=status.HTTP_201_CREATED,
)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)) -> models.Product:
    existing = db.scalar(select(models.Product).where(models.Product.name == payload.name))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Product '{payload.name}' already exists",
        )
    product = models.Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/stores", response_model=list[schemas.StoreOut])
def list_stores(db: Session = Depends(get_db)) -> list[models.Store]:
    return list(db.scalars(select(models.Store).order_by(models.Store.name)).all())


@router.get("/deals", response_model=list[schemas.DealOut])
def list_deals(db: Session = Depends(get_db)) -> list[models.Deal]:
    return list(db.scalars(select(models.Deal)).all())
