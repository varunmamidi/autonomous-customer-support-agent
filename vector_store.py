from functools import lru_cache

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from utils import load_json, BASE_DIR

CHROMA_PATH=str(BASE_DIR/"chroma_db")
from resilience import retry

@lru_cache(maxsize=1)
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

@lru_cache(maxsize=2)
def get_vector_store(collection_name: str):

    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        persist_directory=CHROMA_PATH,
        collection_metadata={"hnsw:space": "cosine"}
    )

def initialize_vector_store(
    filename: str,
    collection_name: str
):

    records = load_json(filename)

    documents = [
        Document(
            page_content=(
                f"Question: {record['question']}\n"
                f"Answer: {record['answer']}"
            ),
            metadata={"id": record["id"]}
        )
        for record in records
    ]

    ids = [record["id"] for record in records]

    vector_store = get_vector_store(collection_name)

    vector_store.add_documents(
        documents=documents,
        ids=ids
    )

    return vector_store
@retry(max_attempts=3, delay=1)
def search_knowledge(
    query: str,
    collection_name: str,
    k: int = 2
) -> list:

    vector_store = get_vector_store(collection_name)

    results = vector_store.similarity_search_with_score(
        query,
        k=k
    )

    return [
        {
            "id": document.metadata["id"],
            "content": document.page_content,
            "distance": round(float(distance), 4)
        }
        for document, distance in results
        if distance <= 0.65
    ]

if __name__ == "__main__":

    initialize_vector_store("faq.json", "faq")

    initialize_vector_store(
        "return_policy.json",
        "return_policy"
    )

    print("Knowledge base initialized successfully")