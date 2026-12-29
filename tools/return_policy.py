from langchain_core.tools import tool
from vector_store import search_knowledge

@tool
def search_return_policy(query: str) -> dict:
    """Retrieve return and refund policies, return periods,
    refund timelines and product return eligibility.
    """

    if not query.strip():
        return {
            "success": False,
            "message": "Return policy query is required"
        }

    try:
        results = search_knowledge(
            query=query,
            collection_name="return_policy"
        )

        if not results:
            return {
                "success": False,
                "message": "No relevant return policy found"
            }

        return {
            "success": True,
            "data": results
        }

    except Exception:
        return {
            "success": False,
            "message": "Return policy service temporarily unavailable"
        }