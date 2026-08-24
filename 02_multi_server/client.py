
"""
MCP Client - Phase 2

What this does:
  1. Launches both servers as a subprocess (stdio transport)
  2. Connects to it via MCP protocol
  3. Lists available tools
  4. Calls each tool and prints results
"""

import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    # Tell the client how to launch the server process
    server_params_text = StdioServerParameters(
        command="python",
        args=["text_server.py"],
    )
    server_params_maths = StdioServerParameters(
        command="python",
        args=["math_server.py"],
    )

    async with stdio_client(server_params_text) as (text_read, text_write):
        async with stdio_client(server_params_maths) as (maths_read, maths_write):

            # text_session = await ClientSession(text_read, text_write).initialize()
            # math_session = await ClientSession(maths_read, maths_write).initialize()

            async with ClientSession(text_read, text_write) as text_session:
                await text_session.initialize()

                text_results = await text_session.list_tools()

                # List tools the server exposes
                tools_result = await text_session.list_tools()
                print("=== Available Tools ===")
                for tool in tools_result.tools:
                    print(f"  {tool.name}: {tool.description}")

                print()

                # Call: greet
                result = await text_session.call_tool("greet", {"name": "David"})
                print(f"greet('David') = {result.content[0].text}")

                # Call: shout
                result = await text_session.call_tool("shout", {"text": "hello world"})
                print(f"shout('David') = {result.content[0].text}")




            async with ClientSession(maths_read, maths_write) as math_session:
                # MCP handshake
                await math_session.initialize()

                # List tools the server exposes
                tools_result = await math_session.list_tools()
                print("=== Available Tools ===")
                for tool in tools_result.tools:
                    print(f"  {tool.name}: {tool.description}")

                print()

                # Call: add
                result = await math_session.call_tool("add", {"a": 3, "b": 7})
                print(f"add(3, 7) = {result.content[0].text}")

                # Call: multiply
                result = await math_session.call_tool("multiply", {"a": 3, "b": 7})
                print(f"multiply(3,7) = {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
