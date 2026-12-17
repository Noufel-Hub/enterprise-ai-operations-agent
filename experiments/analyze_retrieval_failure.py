from src.rag.retriever import retrieve_documents
from src.rag.vector_store import get_vector_store


QUERIES = [
    (
        "Original query",
        "Which checks should operators perform every day "
        "on their equipment?"
    ),
    (
        "Focused query",
        "What is the daily maintenance procedure "
        "for gas analyzers?"
    ),
    (
        "Technical query",
        "Daily preventive maintenance checks for "
        "industrial gas analyzers"
    )
]

EXPECTED_SOURCE = "maintenance_procedures.md"
EXPECTED_PROCEDURE = "MAINT-D01"


def analyze_query(
    label: str,
    query: str,
    k: int
) -> None:

    documents = retrieve_documents(
        query=query,
        k=k,
        min_similarity=0.30
    )

    print("\n" + "=" * 75)
    print(f"Experiment: {label}")
    print(f"Query: {query}")
    print(f"Top K: {k}")
    print("=" * 75)

    procedure_rank = None

    for rank, document in enumerate(documents, start=1):

        contains_procedure = (
            document["source"] == EXPECTED_SOURCE
            and EXPECTED_PROCEDURE.lower()
            in document["content"].lower()
        )

        if contains_procedure and procedure_rank is None:
            procedure_rank = rank

        print(
            f"\nRank {rank} | "
            f"{document['source']} | "
            f"{document['chunk_id']}"
        )

        print(
            f"Similarity: "
            f"{document['similarity']:.4f}"
        )

        print(
            f"Expected procedure found: "
            f"{contains_procedure}"
        )

        if contains_procedure:
            print("\nRetrieved procedure content:")
            print(document["content"])

    print("\nSummary:")
    print(f"Retrieved chunks: {len(documents)}")
    print(f"Procedure rank: {procedure_rank}")
    print(f"Procedure retrieved: {procedure_rank is not None}")


def main() -> None:

    print("Initializing knowledge base...")

    get_vector_store()

    # Experiment 1:
    # Keep the original query and retrieval configuration.
    analyze_query(
        label=QUERIES[0][0],
        query=QUERIES[0][1],
        k=3
    )

    # Experiment 2:
    # Increase K without changing the query.
    analyze_query(
        label="Original query with higher K",
        query=QUERIES[0][1],
        k=5
    )

    # Experiment 3:
    # Improve query specificity without increasing K.
    analyze_query(
        label=QUERIES[1][0],
        query=QUERIES[1][1],
        k=3
    )

    # Experiment 4:
    # Use a more technical search formulation.
    analyze_query(
        label=QUERIES[2][0],
        query=QUERIES[2][1],
        k=3
    )


if __name__ == "__main__":
    main()