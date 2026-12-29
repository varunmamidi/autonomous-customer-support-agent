from langchain_core.tools import tool
from vector_store import search_knowledge
from resilience import logger, TemporaryServiceError

@tool
def search_faq(query: str) -> dict:
    """Search frequently asked questions about shipping,
    delivery, payments, cancellation, warranty and accounts.
    """

    if not query.strip():
        return {
            "success": False,
            "message": "FAQ query is required"
        }

    try:
        results = search_knowledge(
            query=query,
            collection_name="faq"
        )

        if not results:
            return {
                "success": False,
                "message": "No relevant FAQ information found"
            }

        return {
            "success": True,
            "data": results
        }

    except (TemporaryServiceError, TimeoutError):

        logger.exception("FAQ service unavailable")

        return {
            "success": False,
            "error_code": "SERVICE_UNAVAILABLE",
            "message": "FAQ service temporarily unavailable"
        }

    except Exception:

        logger.exception("FAQ search failed")

        return {
            "success": False,
            "error_code": "INTERNAL_ERROR",
            "message": "Unable to retrieve FAQ information"
        }