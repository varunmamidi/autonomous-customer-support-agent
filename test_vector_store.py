from pprint import pprint

from vector_store import get_embeddings
from tools.faq_search import search_faq
from tools.return_policy import search_return_policy

print("\n--- Embedding Test ---")

embedding = get_embeddings().embed_query(
    "How long does delivery take?"
)

print("Dimensions:", len(embedding))
print("First 5 values:", embedding[:5])

print("\n--- FAQ Search ---")

pprint(
    search_faq.invoke({
        "query": "How many days will shipping take?"
    })
)

print("\n--- Payment Search ---")

pprint(
    search_faq.invoke({
        "query": "Can I pay using UPI?"
    })
)

print("\n--- Return Policy Search ---")

pprint(
    search_return_policy.invoke({
        "query": "Can I return opened headphones?"
    })
)

print("\n--- Refund Search ---")

pprint(
    search_return_policy.invoke({
        "query": "When will I receive my money back?"
    })
)

print("\n--- Unrelated Query ---")

pprint(
    search_faq.invoke({
        "query": "Who is the president of America?"
    })
)