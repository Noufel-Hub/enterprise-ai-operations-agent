import asyncio
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient


async def main():

    client = MultiServerMCPClient({
        "industrial_operations": {
            "command": sys.executable,
            "args": [
                "-m",
                "src.mcp_server.server"
            ],
            "transport": "stdio"
        }
    })

    tools = await client.get_tools()

    print("\nDISCOVERED MCP TOOLS")
    print("Number of tools:", len(tools))

    for tool in tools:

        print("\n" + "=" * 60)
        print("NAME:", tool.name)
        print("DESCRIPTION:", tool.description)
        print("ARGUMENTS:", tool.args)


if __name__ == "__main__":
    asyncio.run(main())