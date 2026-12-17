import sys
from pathlib import Path

from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def create_mcp_client() -> MultiServerMCPClient:
    """Create a client for the industrial operations MCP server."""

    return MultiServerMCPClient({
        "industrial_operations": {
            "command": sys.executable,
            "args": [
                "-m",
                "src.mcp_server.server"
            ],
            "transport": "stdio",
            "cwd": str(PROJECT_ROOT)
        }
    })


async def load_mcp_tools() -> list[BaseTool]:
    """Discover operational tools exposed by the MCP server."""

    client = create_mcp_client()

    tools = await client.get_tools()

    return tools