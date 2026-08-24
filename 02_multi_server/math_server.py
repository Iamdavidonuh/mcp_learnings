"""
MCP Server: math-server

Tools:
  - add(a, b)       -> a + b
  - multiply(a, b)  -> a * b
"""

import asyncio
from mcp.server import MCPServer

app = MCPServer(name="math-server")


@app.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@app.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


if __name__ == "__main__":
    asyncio.run(app.run_stdio_async())
