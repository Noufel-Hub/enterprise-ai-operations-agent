from src.rag.vector_store import create_knowledge_base_index


def main():
    print("Building knowledge base index...")

    vector_store = create_knowledge_base_index()

    print("\nFAISS INDEX INFORMATION")

    print("Index type:", type(vector_store.index).__name__)

    print("Embedding dimensions:", vector_store.index.d)

    print("Total indexed vectors:", vector_store.index.ntotal)

    print(
        "Document mappings:",
        len(vector_store.index_to_docstore_id)
    )

    query = "How should abnormal temperature be investigated?"

    print("\nQUERY:", query)

    results = vector_store.similarity_search_with_score(
        query,
        k=3
    )

    for rank, (document, score) in enumerate(
        results,
        start=1
    ):
        print("\n" + "=" * 60)

        print("RANK:", rank)
        print("SIMILARITY:", round(float(score), 4))
        print("METADATA:", document.metadata)
        print("CONTENT:")
        print(document.page_content)


if __name__ == "__main__":
    main()