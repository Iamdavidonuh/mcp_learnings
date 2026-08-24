"""
Platform Gateway Client - Phase 4

Simulates a tenant app connecting to the gateway.
Pass the tenant token as an env var:

  PLATFORM_TOKEN=tok_abc_123 python client.py   # tenant-abc: only add
  PLATFORM_TOKEN=tok_xyz_456 python client.py   # tenant-xyz: all math + shout
"""

import asyncio
import os
import sys
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    token = os.environ.get("PLATFORM_TOKEN")
    if not token:
        print("ERROR: set PLATFORM_TOKEN env var")
        sys.exit(1)

    # App connects to the gateway.
    # It passes its platform token via env var so the gateway can identify it.
    # In production this would be in an auth header on the MCP handshake.
    gateway = StdioServerParameters(
        command="python",
        args=["gateway.py"],
        env={**os.environ, "PLATFORM_TOKEN": token},
    )

    async with stdio_client(gateway) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools_result = await session.list_tools()
            print(f"=== Tools available to this tenant ===")
            for tool in tools_result.tools:
                print(f"  {tool.name}: {tool.description}")
            print()

            tool_names = [t.name for t in tools_result.tools]

            if "add" in tool_names:
                result = await session.call_tool("add", {"a": 10, "b": 5})
                print(f"add(10, 5) = {result.content[0].text}")

            if "multiply" in tool_names:
                result = await session.call_tool("multiply", {"a": 10, "b": 5})
                print(f"multiply(10, 5) = {result.content[0].text}")

            if "shout" in tool_names:
                result = await session.call_tool("shout", {"text": "the platform works"})
                print(f"shout(...) = {result.content[0].text}")

            if "greet" in tool_names:
                result = await session.call_tool("greet", {"name": "David"})
                print(f"greet('David') = {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
