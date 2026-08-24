"""
MCP Client over HTTP - Phase 5

Connects to the server via URL instead of launching a subprocess.
Everything else is identical to before.
"""

import asyncio
from mcp.client import Client


async def main():
    async with Client("http://localhost:8080/mcp") as client:
        tools = await client.list_tools()
        print("=== Tools ===")
        for tool in tools.tools:
            print(f"  {tool.name}: {tool.description}")
        print()

        result = await client.call_tool("add", {"a": 4, "b": 6})
        print(f"add(4, 6) = {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
