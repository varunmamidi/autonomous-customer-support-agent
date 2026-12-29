import re

from langchain_core.tools import tool

from utils import load_json
from resilience import (
    retry,
    logger,
    TemporaryServiceError
)


@retry(max_attempts=3, delay=1)
def fetch_orders():

    return load_json("orders.json")


@tool
def check_order_status(order_id: str = "") -> dict:
    """Retrieve order status, delivery date and carrier
    using a customer order ID such as ORD1005.
    """

    order_id = order_id.strip().upper()

    if not order_id:
        return {
            "success": False,
            "error_code": "MISSING_ORDER_ID",
            "message": "Please provide your order ID"
        }

    if not re.fullmatch(r"ORD\d{4}", order_id):
        return {
            "success": False,
            "error_code": "INVALID_ORDER_ID",
            "message": "Expected format: ORD1005"
        }

    try:

        orders = fetch_orders()

        for order in orders:

            if order["order_id"] == order_id:
                return {
                    "success": True,
                    "data": order
                }

        return {
            "success": False,
            "error_code": "ORDER_NOT_FOUND",
            "message": "Order not found"
        }

    except (TemporaryServiceError, TimeoutError):

        logger.exception("Order service unavailable")

        return {
            "success": False,
            "error_code": "SERVICE_UNAVAILABLE",
            "message": "Order service temporarily unavailable"
        }

    except Exception:

        logger.exception("Unexpected order service error")

        return {
            "success": False,
            "error_code": "INTERNAL_ERROR",
            "message": "Unable to retrieve order details"
        }