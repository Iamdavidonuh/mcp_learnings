"""
Gateway Client - Phase 3

This is the app. It knows nothing about math-server or text-server.
It only talks to the gateway -- one connection, all tools.

Compare to 02_multi_server/client.py:
  - No nested connections
  - No knowledge of backend servers
  - Simpler code
"""

import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    # App only knows about the gateway -- not the backends
    gateway = StdioServerParameters(
        command="python",
        args=["gateway.py"],
    )

    async with stdio_client(gateway) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List tools -- gateway exposes ALL tools from ALL backends
            tools_result = await session.list_tools()
            print("=== Tools visible to app (via gateway) ===")
            for tool in tools_result.tools:
                print(f"  {tool.name}: {tool.description}")

            print()

            # Call math tool -- app doesn't know this lives on math-server
            result = await session.call_tool("add", {"a": 10, "b": 5})
            print(f"add(10, 5) = {result.content[0].text}")

            # Call text tool -- app doesn't know this lives on text-server
            result = await session.call_tool("shout", {"text": "the gateway works"})
            print(f"shout(...) = {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
