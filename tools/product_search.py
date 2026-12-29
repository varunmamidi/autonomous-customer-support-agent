from typing import Optional

from langchain_core.tools import tool
from utils import load_json

from resilience import (
    retry,
    logger,
    TemporaryServiceError
)


@retry(max_attempts=3, delay=1)
def fetch_products():

    return load_json("products.json")

@tool
def search_products(
    query: str,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    availability: Optional[str] = None
) -> dict:
    """Search products by name, category or features.
    Optionally filter by minimum price, maximum price
    and availability such as In Stock or Out of Stock.
    """

    query = query.strip().lower()

    if not query:
        return {
            "success": False,
            "message": "Product search query is required"
        }

    if (
        (min_price is not None and min_price < 0)
        or (max_price is not None and max_price < 0)
        or (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        )
    ):
        return {
            "success": False,
            "message": "Invalid price range"
        }

    if availability is not None:

        availability = availability.strip().lower()

        if availability not in [
            "in stock",
            "out of stock"
        ]:
            return {
                "success": False,
                "error_code": "INVALID_AVAILABILITY",
                "message": "Use In Stock or Out of Stock"
            }

    try:
        products = fetch_products()
        results = []

        for product in products:

            searchable_text = " ".join([
                product["name"],
                product["category"],
                *product["features"]
            ]).lower()

            if not all(
                word in searchable_text
                for word in query.split()
            ):
                continue

            if min_price is not None:
                if product["price"] < min_price:
                    continue

            if max_price is not None:
                if product["price"] > max_price:
                    continue

            if availability:
                if product["availability"].lower() != availability.lower():
                    continue

            results.append(product)

        return {
            "success": True,
            "count": len(results),
            "data": results
        }

    except (TemporaryServiceError, TimeoutError):

        logger.exception("Product service unavailable")

        return {
            "success": False,
            "error_code": "SERVICE_UNAVAILABLE",
            "message": "Product service temporarily unavailable"
        }

    except Exception:

        logger.exception("Product search failed")

        return {
            "success": False,
            "error_code": "INTERNAL_ERROR",
            "message": "Unable to search products"
        }