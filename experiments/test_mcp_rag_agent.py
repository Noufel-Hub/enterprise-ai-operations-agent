import asyncio

from time import perf_counter

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from src.agent.mcp_graph import build_agent
from src.rag.vector_store import get_vector_store


async def main():

    print("Initializing MCP-integrated agent...")

    start = perf_counter()

    agent = await build_agent()

    print(
        f"Agent initialization time: "
        f"{perf_counter() - start:.2f} s"
    )

    print("\nWarming up RAG knowledge base...")

    start = perf_counter()

    vector_store = get_vector_store()

    print(f"Indexed chunks: {vector_store.index.ntotal}")

    print(
        f"RAG initialization time: "
        f"{perf_counter() - start:.2f} s"
    )

    questions = [
        (
            "What is the weekly maintenance procedure?"
        ),
        (
            "Which equipment is offline, and what are "
            "its latest recorded measurements?"
        ),
        (
            "Compare the latest recorded temperature "
            "of GAS-102 with its nominal operating range."
        ),
        (
            "Investigate the recorded warning status "
            "of GAS-102. Retrieve its latest measurements "
            "and historical measurement statistics, "
            "compare them with nominal operating "
            "conditions, and recommend follow-up actions "
            "based on the technical documentation."
        )
    ]

    for question in questions:

        print("\n" + "=" * 80)
        print("QUESTION:", question)

        start = perf_counter()

        result = await agent.ainvoke({
            "messages": [
                HumanMessage(content=question)
            ]
        })

        elapsed = perf_counter() - start

        tool_names = []

        print("\nTOOL EXECUTION TRACE")

        for message in result["messages"]:

            if isinstance(message, AIMessage):

                for tool_call in message.tool_calls:

                    tool_names.append(tool_call["name"])

                    print("\nTOOL CALL:")
                    print("Name:", tool_call["name"])
                    print("Arguments:", tool_call["args"])

            elif isinstance(message, ToolMessage):

                print("\nTOOL RESPONSE:")
                print("Name:", message.name)
                print("Content:", message.content)

        print("\nFINAL ANSWER:")
        print(result["messages"][-1].text)

        print("\nEXECUTION SUMMARY:")
        print("Tools used:", tool_names)
        print("Total tool calls:", len(tool_names))
        print(f"Response time: {elapsed:.2f} s")


if __name__ == "__main__":
    asyncio.run(main())