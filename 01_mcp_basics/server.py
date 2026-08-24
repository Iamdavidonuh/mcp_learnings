"""
MCP Server - Phase 1

Exposes 2 tools over stdio transport:
  - add(a, b)    -> int
  - greet(name)  -> str

Run directly: python server.py
The client launches this as a subprocess and talks via stdin/stdout.
"""

import asyncio
from mcp.server import MCPServer


app = MCPServer(name="demo-server")


@app.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@app.tool()
def greet(name: str) -> str:
    """Return a greeting for the given name."""
    return f"Hello, {name}"


if __name__ == "__main__":
    asyncio.run(app.run_stdio_async())
