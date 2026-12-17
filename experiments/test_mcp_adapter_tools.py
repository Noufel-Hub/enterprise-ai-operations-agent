import asyncio
from pprint import pprint
from time import perf_counter

from src.mcp_client.client import load_mcp_tools


async def main():

    start = perf_counter()

    tools = await load_mcp_tools()

    print("Discovered tools:", len(tools))
    print(f"Discovery time: {perf_counter() - start:.4f} s")

    tools_by_name = {
        tool.name: tool
        for tool in tools
    }

    test_cases = [
        (
            "equipment_status",
            {"equipment_id": "GAS-102"}
        ),
        (
            "latest_measurement",
            {"equipment_id": "GAS-102"}
        ),
        (
            "equipment_by_status",
            {"status": "offline"}
        ),
        (
            "measurement_statistics",
            {"equipment_id": "GAS-101"}
        ),
        (
            "equipment_status",
            {"equipment_id": "GAS-999"}
        )
    ]

    for tool_name, arguments in test_cases:

        print("\n" + "=" * 70)
        print("TOOL:", tool_name)
        print("ARGUMENTS:", arguments)

        selected_tool = tools_by_name[tool_name]

        start = perf_counter()

        result = await selected_tool.ainvoke(arguments)

        elapsed = perf_counter() - start

        print("\nRESULT:")
        pprint(result)

        print("\nRESULT TYPE:", type(result).__name__)
        print(f"EXECUTION TIME: {elapsed:.4f} s")


if __name__ == "__main__":
    asyncio.run(main())