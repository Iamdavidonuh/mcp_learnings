"""
MCP Gateway - Phase 3

What this does:
  - Starts as an MCP server (apps talk to it like any MCP server)
  - On startup: connects to all backend servers, discovers their tools
  - Builds a routing table: tool_name -> which backend session owns it
  - When a tool is called: looks up the route, forwards to the right server

From the app's perspective: one server, all tools.
From the backend's perspective: normal MCP clients connecting to them.
"""

import asyncio
import contextlib
import inspect
import sys
from mcp.server import MCPServer
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


# Backend server definitions.
# In a real platform this comes from config/database per tenant.
BACKENDS = [
    {
        "name": "math-server",
        "command": "python",
        "args": ["../02_multi_server/math_server.py"],
        "token": None,  # gateway holds auth tokens here, apps never see them
    },
    {
        "name": "text-server",
        "command": "python",
        "args": ["../02_multi_server/text_server.py"],
        "token": None,
    },
]


def build_forwarder(tool_name: str, session: ClientSession, input_schema: dict):
    """
    Dynamically build a function whose signature matches the tool's input schema.

    Why: MCPServer inspects the handler's signature to build pydantic validation
    and the tool's JSON schema for clients. If we use **kwargs the schema is empty
    and args are never passed through. So we construct the exact signature.
    """
    props = input_schema.get("properties", {})
    required = set(input_schema.get("required", []))

    # Build (name, default) pairs for each parameter
    params = []
    for param_name in props:
        if param_name in required:
            params.append(inspect.Parameter(param_name, inspect.Parameter.POSITIONAL_OR_KEYWORD))
        else:
            params.append(
                inspect.Parameter(param_name, inspect.Parameter.POSITIONAL_OR_KEYWORD, default=None)
            )

    async def forwarder(**kwargs):
        result = await session.call_tool(tool_name, kwargs)
        return result.content[0].text

    # Replace the signature so MCPServer sees the real params
    forwarder.__signature__ = inspect.Signature(params)
    forwarder.__name__ = tool_name

    return forwarder


class Gateway:
    def __init__(self):
        self.app = MCPServer(name="mcp-gateway")
        self._routes: dict[str, ClientSession] = {}
        self._exit_stack = contextlib.AsyncExitStack()

    async def _connect_backend(self, backend: dict) -> None:
        params = StdioServerParameters(
            command=backend["command"],
            args=backend["args"],
        )

        read, write = await self._exit_stack.enter_async_context(stdio_client(params))
        session = await self._exit_stack.enter_async_context(ClientSession(read, write))
        await session.initialize()

        tools_result = await session.list_tools()
        for tool in tools_result.tools:
            self._routes[tool.name] = session
            print(f"[gateway] registered: {tool.name} -> {backend['name']}", file=sys.stderr)

            forwarder = build_forwarder(tool.name, session, tool.input_schema)

            self.app.add_tool(
                forwarder,
                name=tool.name,
                description=tool.description,
                structured_output=False,
            )

    async def start(self) -> None:
        print("[gateway] connecting to backends...", file=sys.stderr)
        async with self._exit_stack:
            for backend in BACKENDS:
                await self._connect_backend(backend)

            print(f"[gateway] ready. tools: {list(self._routes.keys())}", file=sys.stderr)
            await self.app.run_stdio_async()


async def main():
    await Gateway().start()


if __name__ == "__main__":
    asyncio.run(main())
