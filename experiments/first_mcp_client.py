import asyncio
import sys

import json
from mcp.types import TextContent

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server.server"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()

            for tool in tools.tools:
                print("TOOL NAME:", tool.name)
                print("DESCRIPTION:", tool.description)
                print("INPUT SCHEMA:", tool.inputSchema)

            result = await session.call_tool(
                "equipment_status",
                arguments={"equipment_id": "GAS-102"}
            )

            print("\nTOOL EXECUTION RESULT:")
            if result.isError:
                print("Tool execution failed:", result.content)

            elif result.content:
                content = result.content[0]

                if isinstance(content, TextContent):
                    data = json.loads(content.text)

                    print(data)
                    print(type(data))
                    print(data["status"])

                else:
                    print("Unexpected content type:", type(content))

            else:
                print("No content returned.")


if __name__ == "__main__":
    asyncio.run(main())