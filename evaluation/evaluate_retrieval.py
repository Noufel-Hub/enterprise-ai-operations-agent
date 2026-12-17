import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from time import perf_counter

from src.rag.retriever import retrieve_documents
from src.rag.vector_store import get_vector_store


# Evaluation configuration
K = 3
MIN_SIMILARITY = 0.30

EVALUATION_DIR = Path(__file__).resolve().parent
DATASET_PATH = EVALUATION_DIR / "retrieval_dataset.json"
RESULTS_DIR = EVALUATION_DIR / "results"


def load_dataset() -> list[dict]:
    """Load retrieval evaluation questions and expected results."""

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_case(case: dict) -> dict:
    """Evaluate retrieval quality for one question."""

    start_time = perf_counter()

    documents = retrieve_documents(
        query=case["query"],
        k=K,
        min_similarity=MIN_SIMILARITY
    )

    latency_ms = (perf_counter() - start_time) * 1000

    expected_sources = case["expected_sources"]
    expected_procedure = case["expected_procedure"]
    expected_rejection = case["expected_rejection"]

    retrieved_sources = [
        document["source"]
        for document in documents
    ]

    actual_rejection = len(documents) == 0

    # Find the rank of the first relevant source.
    first_relevant_rank = None

    for rank, document in enumerate(documents, start=1):
        if document["source"] in expected_sources:
            first_relevant_rank = rank
            break

    hit_at_1 = None
    hit_at_3 = None
    reciprocal_rank = None

    if not expected_rejection:
        hit_at_1 = int(first_relevant_rank == 1)

        hit_at_3 = int(
            first_relevant_rank is not None
            and first_relevant_rank <= K
        )

        reciprocal_rank = (
            1 / first_relevant_rank
            if first_relevant_rank is not None
            else 0.0
        )

    # Check whether the expected procedure appears
    # in a chunk from the correct source.
    procedure_hit = None

    if expected_procedure is not None:
        procedure_hit = int(
            any(
                document["source"] in expected_sources
                and expected_procedure.lower()
                in document["content"].lower()
                for document in documents
            )
        )

    rejection_correct = (
        actual_rejection == expected_rejection
    )

    # Determine whether the evaluation case passed.
    if expected_rejection:
        passed = actual_rejection

    else:
        passed = (
            hit_at_3 == 1
            and (
                procedure_hit is None
                or procedure_hit == 1
            )
        )

    return {
        "id": case["id"],
        "category": case["category"],
        "query": case["query"],
        "expected_sources": expected_sources,
        "expected_procedure": expected_procedure,
        "expected_rejection": expected_rejection,
        "actual_rejection": actual_rejection,
        "rejection_correct": rejection_correct,
        "retrieved_sources": retrieved_sources,
        "document_count": len(documents),
        "first_relevant_rank": first_relevant_rank,
        "hit_at_1": hit_at_1,
        "hit_at_3": hit_at_3,
        "reciprocal_rank": reciprocal_rank,
        "procedure_hit_at_3": procedure_hit,
        "latency_ms": latency_ms,
        "passed": passed,
        "retrieved_documents": documents
    }


def calculate_metrics(results: list[dict]) -> dict:
    """Aggregate retrieval evaluation results."""

    in_domain = [
        result for result in results
        if not result["expected_rejection"]
    ]

    out_of_domain = [
        result for result in results
        if result["expected_rejection"]
    ]

    procedure_cases = [
        result for result in results
        if result["expected_procedure"] is not None
    ]

    latencies = [
        result["latency_ms"]
        for result in results
    ]

    passed_cases = sum(
        result["passed"]
        for result in results
    )

    return {
        "total_cases": len(results),
        "in_domain_cases": len(in_domain),
        "out_of_domain_cases": len(out_of_domain),
        "procedure_cases": len(procedure_cases),
        "passed_cases": passed_cases,
        "failed_cases": len(results) - passed_cases,

        "overall_pass_rate": (
            passed_cases / len(results)
        ),

        "hit_at_1": mean(
            result["hit_at_1"]
            for result in in_domain
        ),

        "hit_at_3": mean(
            result["hit_at_3"]
            for result in in_domain
        ),

        "mrr": mean(
            result["reciprocal_rank"]
            for result in in_domain
        ),

        "procedure_hit_at_3": mean(
            result["procedure_hit_at_3"]
            for result in procedure_cases
        ),

        "out_of_domain_rejection_accuracy": mean(
            result["actual_rejection"]
            for result in out_of_domain
        ),

        "in_domain_acceptance_rate": mean(
            not result["actual_rejection"]
            for result in in_domain
        ),

        "overall_rejection_accuracy": mean(
            result["rejection_correct"]
            for result in results
        ),

        "mean_latency_ms": mean(latencies),
        "median_latency_ms": median(latencies),
        "min_latency_ms": min(latencies),
        "max_latency_ms": max(latencies)
    }


def print_case_result(result: dict) -> None:
    """Display the result of one evaluation case."""

    status = "PASS" if result["passed"] else "FAIL"

    print("\n" + "=" * 75)
    print(f"{result['id']} | {status}")
    print(f"Category: {result['category']}")
    print(f"Query: {result['query']}")
    print(f"Latency: {result['latency_ms']:.2f} ms")

    if result["expected_rejection"]:
        print("Expected: No relevant documents")
        print(
            f"Correct rejection: "
            f"{result['rejection_correct']}"
        )

    else:
        print(f"Hit@1: {result['hit_at_1']}")
        print(f"Hit@3: {result['hit_at_3']}")
        print(
            f"Reciprocal rank: "
            f"{result['reciprocal_rank']:.3f}"
        )

        if result["expected_procedure"] is not None:
            print(
                f"Expected procedure: "
                f"{result['expected_procedure']}"
            )
            print(
                f"Procedure Hit@3: "
                f"{result['procedure_hit_at_3']}"
            )

    print("\nRetrieved documents:")

    if not result["retrieved_documents"]:
        print("  No documents retrieved.")

    for rank, document in enumerate(
        result["retrieved_documents"],
        start=1
    ):
        print(
            f"  {rank}. {document['source']} | "
            f"{document['chunk_id']} | "
            f"Similarity: {document['similarity']:.4f}"
        )


def print_summary(
    metrics: dict,
    initialization_seconds: float
) -> None:
    """Display aggregated evaluation metrics."""

    print("\n" + "=" * 75)
    print("RETRIEVAL EVALUATION SUMMARY")
    print("=" * 75)

    print(f"Total cases: {metrics['total_cases']}")
    print(f"In-domain cases: {metrics['in_domain_cases']}")
    print(f"Out-of-domain cases: {metrics['out_of_domain_cases']}")
    print(f"Procedure cases: {metrics['procedure_cases']}")
    print(f"Passed cases: {metrics['passed_cases']}")
    print(f"Failed cases: {metrics['failed_cases']}")

    print("\nQuality metrics:")
    print(f"Overall pass rate: {metrics['overall_pass_rate']:.2%}")
    print(f"Hit@1: {metrics['hit_at_1']:.2%}")
    print(f"Hit@3: {metrics['hit_at_3']:.2%}")
    print(f"MRR: {metrics['mrr']:.4f}")
    print(
        f"Procedure Hit@3: "
        f"{metrics['procedure_hit_at_3']:.2%}"
    )
    print(
        f"Out-of-domain rejection accuracy: "
        f"{metrics['out_of_domain_rejection_accuracy']:.2%}"
    )
    print(
        f"In-domain acceptance rate: "
        f"{metrics['in_domain_acceptance_rate']:.2%}"
    )
    print(
        f"Overall rejection accuracy: "
        f"{metrics['overall_rejection_accuracy']:.2%}"
    )

    print("\nPerformance metrics:")
    print(
        f"Index initialization: "
        f"{initialization_seconds:.2f} s"
    )
    print(
        f"Mean retrieval latency: "
        f"{metrics['mean_latency_ms']:.2f} ms"
    )
    print(
        f"Median retrieval latency: "
        f"{metrics['median_latency_ms']:.2f} ms"
    )
    print(
        f"Minimum retrieval latency: "
        f"{metrics['min_latency_ms']:.2f} ms"
    )
    print(
        f"Maximum retrieval latency: "
        f"{metrics['max_latency_ms']:.2f} ms"
    )


def main() -> None:
    """Run the retrieval evaluation and save the results."""

    dataset = load_dataset()

    print("=" * 75)
    print("RAG RETRIEVAL EVALUATION")
    print("=" * 75)

    print(f"Evaluation cases: {len(dataset)}")
    print(f"Top K: {K}")
    print(f"Minimum similarity: {MIN_SIMILARITY}")

    # Initialize the knowledge base separately from retrieval.
    print("\nInitializing knowledge base...")

    start_time = perf_counter()

    vector_store = get_vector_store()

    initialization_seconds = perf_counter() - start_time

    print(f"Indexed chunks: {vector_store.index.ntotal}")
    print(
        f"Initialization completed in "
        f"{initialization_seconds:.2f} seconds."
    )

    # Warm up the query embedding and search pipeline.
    retrieve_documents(
        query="Gas analyzer operating conditions",
        k=K,
        min_similarity=MIN_SIMILARITY
    )

    # Evaluate every question.
    results = []

    for case in dataset:
        result = evaluate_case(case)
        results.append(result)
        print_case_result(result)

    # Calculate aggregated metrics.
    metrics = calculate_metrics(results)

    print_summary(metrics, initialization_seconds)

    # Create a detailed evaluation report.
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),

        "configuration": {
            "k": K,
            "min_similarity": MIN_SIMILARITY,
            "embedding_model": (
                "sentence-transformers/all-MiniLM-L6-v2"
            ),
            "indexed_chunks": vector_store.index.ntotal,
            "initialization_seconds": initialization_seconds
        },

        "metrics": metrics,
        "results": results
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = RESULTS_DIR / "retrieval_evaluation.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nEvaluation report saved to:\n{report_path}")


if __name__ == "__main__":
    main()