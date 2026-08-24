"""
MCP Server over HTTP - Phase 5

Same tools as before: add, multiply.
Only difference from Phase 2: runs over HTTP instead of stdio.

Run this first: python server.py
Then run: python client.py
"""

import asyncio
from mcp.server import MCPServer

app = MCPServer(name="math-server-http")


@app.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@app.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


if __name__ == "__main__":
    # Listens on port 8080, any interface
    # MCP endpoint will be at http://localhost:8080/mcp
    asyncio.run(app.run_streamable_http_async(host="0.0.0.0", port=8080))
