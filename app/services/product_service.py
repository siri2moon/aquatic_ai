from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path

logger = logging.getLogger(__name__)

PRODUCTS_PATH = Path(__file__).resolve().parent.parent / "data" / "products.json"

MAX_PER_CATEGORY = 2
MAX_TOTAL = 5


@lru_cache(maxsize=1)
def _load_products() -> list[dict]:
    """Load products from JSON file (cached in memory)."""
    with open(PRODUCTS_PATH) as f:
        data = json.load(f)
    return data["products"]


def get_all_products() -> list[dict]:
    """Return all products."""
    return _load_products()


def get_categories() -> list[str]:
    """Return sorted list of unique categories."""
    return sorted({p["category"] for p in _load_products()})


def _extract_search_terms(specs: dict) -> list[str]:
    """Extract search terms from specs dict, normalised to lowercase."""
    terms: list[str] = []

    # Simple string fields
    for key in ("style", "substrate", "lighting", "mood", "tank_size"):
        val = specs.get(key)
        if isinstance(val, str) and val:
            terms.append(val.lower())

    # List fields
    for key in ("hardscape", "fish"):
        val = specs.get(key)
        if isinstance(val, list):
            terms.extend(item.lower() for item in val if isinstance(item, str))
        elif isinstance(val, str) and val:
            terms.append(val.lower())

    # Plants — can be dict with zones or flat list
    plants = specs.get("plants")
    if isinstance(plants, dict):
        for zone_plants in plants.values():
            if isinstance(zone_plants, list):
                terms.extend(p.lower() for p in zone_plants if isinstance(p, str))
    elif isinstance(plants, list):
        terms.extend(p.lower() for p in plants if isinstance(p, str))

    return terms


def _score_product(product: dict, search_terms: list[str]) -> int:
    """Score a product against search terms. Exact tag match = 3, substring = 1."""
    score = 0
    tags = product.get("tags", [])

    for term in search_terms:
        for tag in tags:
            if tag == term:
                score += 3
            elif tag in term or term in tag:
                score += 1

    return score


def match_products(specs: dict) -> list[dict]:
    """Match products to aquarium specs. Returns top products with scores."""
    products = _load_products()
    search_terms = _extract_search_terms(specs)

    if not search_terms:
        return []

    # Score all products
    scored = []
    for product in products:
        score = _score_product(product, search_terms)
        if score > 0:
            scored.append((score, product))

    # Sort by score descending
    scored.sort(key=lambda x: x[0], reverse=True)

    # Limit: max per category, max total
    results: list[dict] = []
    category_count: dict[str, int] = {}

    for score, product in scored:
        cat = product["category"]
        if category_count.get(cat, 0) >= MAX_PER_CATEGORY:
            continue

        results.append({
            "id": product["id"],
            "name": product["name"],
            "link": product["link"],
            "category": product["category"],
            "description": product["description"],
            "price_range": product["price_range"],
            "image_url": product.get("image_url", ""),
            "match_score": score,
        })
        category_count[cat] = category_count.get(cat, 0) + 1

        if len(results) >= MAX_TOTAL:
            break

    return results
