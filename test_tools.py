from pprint import pprint

from tools.order_status import check_order_status
from tools.product_search import search_products

print("\n--- Valid Order ---")

pprint(
    check_order_status.invoke({
        "order_id": "ORD1005"
    })
)

print("\n--- Unknown Order ---")

pprint(
    check_order_status.invoke({
        "order_id": "ORD9999"
    })
)

print("\n--- Invalid Order ---")

pprint(
    check_order_status.invoke({
        "order_id": "ABC123"
    })
)

print("\n--- Product Search ---")

pprint(
    search_products.invoke({
        "query": "wireless headphones",
        "max_price": 5000
    })
)

print("\n--- Feature Search ---")

pprint(
    search_products.invoke({
        "query": "black mechanical keyboard"
    })
)