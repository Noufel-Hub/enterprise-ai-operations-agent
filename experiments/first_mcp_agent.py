import asyncio

from time import perf_counter

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from src.agent.mcp_graph import build_agent


async def main():

    print("Initializing MCP-integrated agent...")

    start = perf_counter()

    agent = await build_agent()

    print(
        f"Agent initialization time: "
        f"{perf_counter() - start:.2f} s"
    )

    question = (
        "What is the recorded status of GAS-102 "
        "and what are its latest recorded temperature "
        "and pressure measurements?"
    )

    print("\nQUESTION:", question)

    start = perf_counter()

    result = await agent.ainvoke({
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
            print("Content:", message.content)

    print("\nFINAL ANSWER:")
    print(result["messages"][-1].text)

    print(f"\nTOTAL RESPONSE TIME: {elapsed:.2f} s")


if __name__ == "__main__":
    asyncio.run(main())