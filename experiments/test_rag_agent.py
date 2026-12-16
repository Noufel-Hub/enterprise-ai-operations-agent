from time import perf_counter

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from src.agent.graph import agent
from src.rag.vector_store import get_vector_store


def main():

    print("Warming up the RAG knowledge base...")

    start = perf_counter()

    vector_store = get_vector_store()

    print(
        f"Indexed chunks: {vector_store.index.ntotal}"
    )

    print(
        f"Initialization time: "
        f"{perf_counter() - start:.2f} seconds"
    )

    questions = [
        "What is the weekly maintenance procedure?",

        "What is the latest recorded temperature "
        "of GAS-102?",

        "Is GAS-102 operating within its nominal "
        "temperature range? Explain your conclusion "
        "using the recorded measurement and "
        "technical documentation.",

        "GAS-102 has a warning status. Investigate "
        "its latest measurements, compare them with "
        "nominal operating conditions, and recommend "
        "appropriate follow-up actions based on "
        "the technical documentation.",

        "What is the capital of Switzerland?"
    ]

    for question in questions:

        print("\n" + "=" * 80)
        print("QUESTION:", question)

        start = perf_counter()

        result = agent.invoke({
            "messages": [
                HumanMessage(content=question)
            ]
        })

        elapsed = perf_counter() - start

        print("\nTOOL EXECUTION TRACE")

        for message in result["messages"]:

            if isinstance(message, AIMessage):

                for tool_call in message.tool_calls:

                    print("\nTOOL CALL:")
                    print("Name:", tool_call["name"])
                    print("Arguments:", tool_call["args"])

            elif isinstance(message, ToolMessage):

                print("\nTOOL RESPONSE:")
                print("Name:", message.name)
                print(
                    "Preview:",
                    str(message.content)[:350]
                )

        final_message = result["messages"][-1]

        print("\nFINAL ANSWER:")
        print(final_message.text)

        print(f"\nTOTAL RESPONSE TIME: {elapsed:.2f} s")


if __name__ == "__main__":
    main()