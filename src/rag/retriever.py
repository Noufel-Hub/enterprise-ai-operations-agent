from src.rag.vector_store import get_vector_store


def retrieve_documents(
    query: str,
    k: int = 3,
    min_similarity: float = 0.30
) -> list[dict]:
    """Retrieve relevant technical knowledge with source metadata."""

    if not query.strip():
        raise ValueError("The retrieval query cannot be empty.")

    if k < 1:
        raise ValueError("k must be at least 1.")

    if not -1.0 <= min_similarity <= 1.0:
        raise ValueError(
            "min_similarity must be between -1 and 1."
        )

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query,
        k=k
    )

    retrieved_documents = []

    for document, score in results:

        if float(score) < min_similarity:
            continue

        retrieved_documents.append({
            "content": document.page_content,
            "source": document.metadata["source"],
            "chunk_id": document.metadata["chunk_id"],
            "start_index": document.metadata["start_index"],
            "similarity": float(score)
        })

    return retrieved_documents