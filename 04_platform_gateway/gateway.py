"""
Platform Gateway - Phase 4

What this adds over Phase 3:
  - Reads tenant config from config.yaml
  - Validates platform token on every initialize() handshake
  - Connects to that tenant's backends only
  - Filters tools based on tools_allowed per backend
  - Each tenant sees a different set of tools

Still naive:
  - Token validation is a dict lookup, not real auth
  - No reconnection logic
  - No rate limiting
  - Single process, not distributed
"""

import asyncio
import contextlib
import inspect
import sys
from pathlib import Path

import yaml
from mcp.server import MCPServer
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------

def load_config() -> dict:
    config_path = Path(__file__).parent / "config.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def get_tenant_by_token(config: dict, token: str) -> dict | None:
    """Look up tenant by platform token. Returns None if token is invalid."""
    for tenant in config["tenants"]:
        if tenant["platform_token"] == token:
            return tenant
    return None


# ---------------------------------------------------------------------------
# Tool filtering
# ---------------------------------------------------------------------------

def is_tool_allowed(tool_name: str, tools_allowed: list[str]) -> bool:
    """Check if a tool is allowed based on the tools_allowed list."""
    if "*" in tools_allowed:
        return True
    return tool_name in tools_allowed


# ---------------------------------------------------------------------------
# Forwarder -- same as Phase 3
# Dynamically builds a function with the right signature so MCPServer
# can build proper validation and schema from it.
# ---------------------------------------------------------------------------

def build_forwarder(tool_name: str, session: ClientSession, input_schema: dict):
    props = input_schema.get("properties", {})
    required = set(input_schema.get("required", []))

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

    forwarder.__signature__ = inspect.Signature(params)
    forwarder.__name__ = tool_name
    return forwarder


# ---------------------------------------------------------------------------
# Per-tenant gateway
# Each tenant that connects gets their own MCPServer instance with only
# their allowed tools registered on it.
# ---------------------------------------------------------------------------

class TenantGateway:
    """
    Represents one tenant's view of the gateway.
    Owns the backend connections for that tenant and exposes
    only their allowed tools.
    """

    def __init__(self, tenant: dict):
        self.tenant_id = tenant["tenant_id"]
        self.backends = tenant["backends"]
        # Each tenant gets their own MCPServer instance
        self.app = MCPServer(name=f"gateway:{self.tenant_id}")
        self._exit_stack = contextlib.AsyncExitStack()

    async def connect(self) -> None:
        """Connect to all backends, discover tools, register allowed ones."""
        await self._exit_stack.__aenter__()

        for backend in self.backends:
            params = StdioServerParameters(
                command=backend["command"],
                args=backend["args"],
            )

            read, write = await self._exit_stack.enter_async_context(stdio_client(params))
            session = await self._exit_stack.enter_async_context(ClientSession(read, write))
            await session.initialize()

            tools_result = await session.list_tools()
            for tool in tools_result.tools:
                if not is_tool_allowed(tool.name, backend["tools_allowed"]):
                    print(
                        f"[gateway] {self.tenant_id}: blocked {tool.name} (not in tools_allowed)",
                        file=sys.stderr,
                    )
                    continue

                print(
                    f"[gateway] {self.tenant_id}: registered {tool.name} -> {backend['name']}",
                    file=sys.stderr,
                )
                forwarder = build_forwarder(tool.name, session, tool.input_schema)
                self.app.add_tool(forwarder, name=tool.name, description=tool.description, structured_output=False)

    async def serve(self) -> None:
        """Serve this tenant over stdio."""
        async with self._exit_stack:
            await self.app.run_stdio_async()

    async def shutdown(self) -> None:
        await self._exit_stack.aclose()


# ---------------------------------------------------------------------------
# Gateway entrypoint
# Reads the platform token from an env var, looks up the tenant,
# then serves that tenant's tool view over stdio.
# ---------------------------------------------------------------------------

async def main():
    import os

    config = load_config()

    # The platform token is how the gateway knows which tenant is connecting.
    # In production this comes from the MCP handshake/auth header.
    # For now we read it from an env var to keep the example simple.
    token = os.environ.get("PLATFORM_TOKEN")
    if not token:
        print("[gateway] ERROR: PLATFORM_TOKEN env var not set", file=sys.stderr)
        sys.exit(1)

    tenant = get_tenant_by_token(config, token)
    if not tenant:
        print(f"[gateway] ERROR: invalid token: {token}", file=sys.stderr)
        sys.exit(1)

    print(f"[gateway] tenant identified: {tenant['tenant_id']}", file=sys.stderr)

    gw = TenantGateway(tenant)
    await gw.connect()
    await gw.serve()


if __name__ == "__main__":
    asyncio.run(main())
