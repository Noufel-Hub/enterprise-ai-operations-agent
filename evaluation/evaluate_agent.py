import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from time import perf_counter

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from src.agent.mcp_graph import build_agent
from src.rag.vector_store import get_vector_store


EVALUATION_DIR = Path(__file__).resolve().parent
DATASET_PATH = EVALUATION_DIR / "agent_dataset.json"
RESULTS_DIR = EVALUATION_DIR / "results"


def load_dataset() -> list[dict]:
    """Load agent evaluation cases."""

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def extract_tool_calls(messages: list) -> list[dict]:
    """Extract tool names and arguments from agent messages."""

    tool_calls = []

    for message in messages:

        if isinstance(message, AIMessage):

            for tool_call in message.tool_calls:

                tool_calls.append({
                    "name": tool_call["name"],
                    "arguments": tool_call["args"],
                    "id": tool_call.get("id")
                })

    return tool_calls


def extract_tool_results(messages: list) -> list[dict]:
    """Capture tool responses for evidence inspection."""

    return [
        {
            "name": message.name,
            "tool_call_id": message.tool_call_id,
            "status": message.status,
            "content": message.content
        }
        for message in messages
        if isinstance(message, ToolMessage)
    ]


def check_tool_arguments(
    expected_arguments: list[dict],
    actual_calls: list[dict]
) -> list[dict]:
    """Check whether required tool arguments were supplied."""

    checks = []

    for expected in expected_arguments:

        matched = any(
            call["name"] == expected["tool"]
            and all(
                call["arguments"].get(key) == value
                for key, value in expected["arguments"].items()
            )
            for call in actual_calls
        )

        checks.append({
            "tool": expected["tool"],
            "expected_arguments": expected["arguments"],
            "passed": matched
        })

    return checks


async def evaluate_case(agent, case: dict) -> dict:
    """Evaluate one end-to-end agent interaction."""

    start_time = perf_counter()

    try:

        result = await agent.ainvoke({
            "messages": [
                HumanMessage(content=case["question"])
            ]
        })

    except Exception as exc:

        return {
            "id": case["id"],
            "category": case["category"],
            "question": case["question"],
            "status": "execution_error",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "latency_seconds": perf_counter() - start_time,
            "passed": None
        }

    latency_seconds = perf_counter() - start_time

    messages = result["messages"]

    final_answer = messages[-1].text

    tool_calls = extract_tool_calls(messages)
    tool_results = extract_tool_results(messages)

    actual_tools = [
        call["name"]
        for call in tool_calls
    ]

    expected_tools = case["expected_tools"]

    missing_tools = [
        name for name in expected_tools
        if name not in actual_tools
    ]

    additional_tools = sorted(
        set(actual_tools) - set(expected_tools)
    )

    tool_selection_passed = len(missing_tools) == 0

    argument_checks = check_tool_arguments(
        expected_arguments=case["expected_tool_arguments"],
        actual_calls=tool_calls
    )

    arguments_passed = all(
        check["passed"]
        for check in argument_checks
    )

    answer_checks = [
        {
            "expected_content": expected,
            "passed": expected.casefold() in final_answer.casefold()
        }
        for expected in case["expected_answer_contains"]
    ]

    answer_content_passed = all(
        check["passed"]
        for check in answer_checks
    )

    passed = (
        tool_selection_passed
        and arguments_passed
        and answer_content_passed
    )

    return {
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "status": "completed",
        "expected_tools": expected_tools,
        "actual_tools": actual_tools,
        "missing_tools": missing_tools,
        "additional_tools": additional_tools,
        "tool_selection_passed": tool_selection_passed,
        "argument_checks": argument_checks,
        "arguments_passed": arguments_passed,
        "answer_checks": answer_checks,
        "answer_content_passed": answer_content_passed,
        "tool_call_count": len(tool_calls),
        "tool_calls": tool_calls,
        "tool_results": tool_results,
        "final_answer": final_answer,
        "latency_seconds": latency_seconds,
        "passed": passed
    }


def calculate_metrics(results: list[dict]) -> dict:
    """Calculate aggregate agent evaluation metrics."""

    completed = [
        result for result in results
        if result["status"] == "completed"
    ]

    errors = [
        result for result in results
        if result["status"] == "execution_error"
    ]

    passed = [
        result for result in completed
        if result["passed"]
    ]

    argument_cases = [
        result for result in completed
        if result["argument_checks"]
    ]

    latencies = [
        result["latency_seconds"]
        for result in completed
    ]

    return {
        "total_cases": len(results),
        "completed_cases": len(completed),
        "execution_errors": len(errors),
        "passed_cases": len(passed),
        "failed_quality_cases": len(completed) - len(passed),

        "execution_success_rate": (
            len(completed) / len(results)
        ),

        "overall_pass_rate": (
            len(passed) / len(results)
        ),

        "quality_pass_rate": (
            len(passed) / len(completed)
            if completed else None
        ),

        "required_tool_selection_rate": (
            mean(
                result["tool_selection_passed"]
                for result in completed
            )
            if completed else None
        ),

        "argument_correctness_rate": (
            mean(
                result["arguments_passed"]
                for result in argument_cases
            )
            if argument_cases else None
        ),

        "answer_content_pass_rate": (
            mean(
                result["answer_content_passed"]
                for result in completed
            )
            if completed else None
        ),

        "total_tool_calls": sum(
            result["tool_call_count"]
            for result in completed
        ),

        "mean_tool_calls": (
            mean(
                result["tool_call_count"]
                for result in completed
            )
            if completed else None
        ),

        "mean_latency_seconds": (
            mean(latencies) if latencies else None
        ),

        "median_latency_seconds": (
            median(latencies) if latencies else None
        ),

        "min_latency_seconds": (
            min(latencies) if latencies else None
        ),

        "max_latency_seconds": (
            max(latencies) if latencies else None
        )
    }


def print_case_result(result: dict) -> None:
    """Display individual evaluation results."""

    print("\n" + "=" * 75)
    print(f"Case: {result['id']}")
    print(f"Category: {result['category']}")
    print(f"Question: {result['question']}")
    print(f"Latency: {result['latency_seconds']:.2f} s")

    if result["status"] == "execution_error":

        print("Status: EXECUTION ERROR")
        print(f"Error type: {result['error_type']}")
        print(f"Error: {result['error']}")
        return

    print(
        f"Status: "
        f"{'PASS' if result['passed'] else 'FAIL'}"
    )

    print("\nTool calls:")

    for call in result["tool_calls"]:

        print(f"  Tool: {call['name']}")
        print(f"  Arguments: {call['arguments']}")

    print("\nAutomated checks:")

    print(
        f"Required tools: "
        f"{result['tool_selection_passed']}"
    )

    print(
        f"Tool arguments: "
        f"{result['arguments_passed']}"
    )

    print(
        f"Answer content: "
        f"{result['answer_content_passed']}"
    )

    if result["missing_tools"]:
        print(f"Missing tools: {result['missing_tools']}")

    if result["additional_tools"]:
        print(f"Additional tools: {result['additional_tools']}")

    for check in result["answer_checks"]:

        status = "PASS" if check["passed"] else "FAIL"

        print(
            f"  {status}: "
            f"{check['expected_content']}"
        )

    print("\nFinal answer:")
    print(result["final_answer"])


def print_summary(metrics: dict) -> None:
    """Display aggregate evaluation metrics."""

    print("\n" + "=" * 75)
    print("AGENT EVALUATION SUMMARY")
    print("=" * 75)

    for key, value in metrics.items():

        label = key.replace("_", " ").capitalize()

        if value is None:
            print(f"{label}: N/A")

        elif key.endswith("_rate"):
            print(f"{label}: {value:.2%}")

        elif isinstance(value, float):
            print(f"{label}: {value:.2f}")

        else:
            print(f"{label}: {value}")


async def main() -> None:
    """Initialize and evaluate the MCP-integrated agent."""

    dataset = load_dataset()

    print("=" * 75)
    print("END-TO-END AGENT EVALUATION")
    print("=" * 75)

    print(f"Evaluation cases: {len(dataset)}")

    print("\nInitializing MCP-integrated agent...")

    start_time = perf_counter()

    agent = await build_agent()

    agent_initialization_seconds = (
        perf_counter() - start_time
    )

    print(
        f"Agent initialization: "
        f"{agent_initialization_seconds:.2f} s"
    )

    print("\nInitializing RAG knowledge base...")

    start_time = perf_counter()

    vector_store = await asyncio.to_thread(
        get_vector_store
    )

    rag_initialization_seconds = (
        perf_counter() - start_time
    )

    print(f"Indexed chunks: {vector_store.index.ntotal}")

    print(
        f"RAG initialization: "
        f"{rag_initialization_seconds:.2f} s"
    )

    results = []

    for case in dataset:

        result = await evaluate_case(agent, case)

        results.append(result)

        print_case_result(result)

        # Small delay between cases to reduce API request bursts.
        await asyncio.sleep(2)

    metrics = calculate_metrics(results)

    print_summary(metrics)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),

        "configuration": {
            "llm": "gemini-3.5-flash-lite",
            "architecture": "MCP-integrated LangGraph agent",
            "indexed_chunks": vector_store.index.ntotal,
            "agent_initialization_seconds": (
                agent_initialization_seconds
            ),
            "rag_initialization_seconds": (
                rag_initialization_seconds
            )
        },

        "metrics": metrics,
        "results": results
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = RESULTS_DIR / "agent_evaluation.json"

    with report_path.open("w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nEvaluation report saved to:\n{report_path}")


if __name__ == "__main__":
    asyncio.run(main())