from __future__ import annotations

from fastapi import APIRouter

from app.services.product_service import get_all_products, get_categories

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
async def list_products() -> dict:
    """Return all affiliate products."""
    products = get_all_products()
    return {"products": products}


@router.get("/categories")
async def list_categories() -> dict:
    """Return all product categories."""
    categories = get_categories()
    return {"categories": categories}
