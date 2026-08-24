"""
MCP Client - Phase 1

What this does:
  1. Launches server.py as a subprocess (stdio transport)
  2. Connects to it via MCP protocol
  3. Lists available tools
  4. Calls each tool and prints results
"""

import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    # Tell the client how to launch the server process
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # MCP handshake
            await session.initialize()

            # List tools the server exposes
            tools_result = await session.list_tools()
            print("=== Available Tools ===")
            for tool in tools_result.tools:
                print(f"  {tool.name}: {tool.description}")

            print()

            # Call: add
            result = await session.call_tool("add", {"a": 3, "b": 7})
            print(f"add(3, 7) = {result.content[0].text}")

            # Call: greet
            result = await session.call_tool("greet", {"name": "David"})
            print(f"greet('David') = {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
