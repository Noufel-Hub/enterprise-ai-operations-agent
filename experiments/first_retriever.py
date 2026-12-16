from time import perf_counter

from src.rag.retriever import retrieve_documents
from src.rag.vector_store import get_vector_store


def main():

    queries = [
        "How should abnormal temperature be investigated?",
        "What is the weekly maintenance procedure?",
        "What should an incident report contain?",
        "How should abnormal pressure be investigated?",
        "What is the capital of Switzerland?"
    ]

    for query in queries:

        start = perf_counter()

        results = retrieve_documents(query, k=3)

        elapsed = perf_counter() - start

        print("\n" + "=" * 70)
        print("QUERY:", query)
        print(f"RETRIEVAL TIME: {elapsed:.4f} seconds")

        for rank, result in enumerate(results, start=1):

            print(f"\nRANK: {rank}")
            print("SOURCE:", result["source"])
            print("CHUNK ID:", result["chunk_id"])
            print(f"SIMILARITY: {result['similarity']:.4f}")
            print("CONTENT PREVIEW:")
            print(result["content"][:250])

    print("\n" + "=" * 70)
    print("CACHE INFORMATION:")
    print(get_vector_store.cache_info())

    print("\nVERIFYING OBJECT REUSE:")

    first_store = get_vector_store()
    second_store = get_vector_store()

    print("Same vector store:", first_store is second_store)


if __name__ == "__main__":
    main()