from time import perf_counter

from langchain_core.messages import HumanMessage, AIMessage

from src.agent.graph import agent
from src.rag.vector_store import get_vector_store


def main():

    print("Warming up knowledge base...")
    get_vector_store()

    questions = [
        (
            "Is GAS-102 operating within its nominal "
            "temperature range? Explain your conclusion "
            "using the recorded measurement and "
            "technical documentation."
        ),
        (
            "GAS-102 has a warning status. Investigate "
            "its latest measurements, compare them with "
            "nominal operating conditions, and recommend "
            "appropriate follow-up actions based on "
            "the technical documentation."
        )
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

        print("\nTOOLS USED:")

        for message in result["messages"]:

            if isinstance(message, AIMessage):

                for tool_call in message.tool_calls:

                    print(
                        tool_call["name"],
                        tool_call["args"]
                    )

        print("\nFINAL ANSWER:")
        print(result["messages"][-1].text)

        print(
            f"\nRESPONSE TIME: "
            f"{perf_counter() - start:.2f} s"
        )


if __name__ == "__main__":
    main()