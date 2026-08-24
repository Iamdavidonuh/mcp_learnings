"""
MCP Server: text-server

Tools:
  - greet(name)  -> "Hello, <name>"
  - shout(text)  -> "<TEXT>" (uppercase)
"""

import asyncio
from mcp.server import MCPServer

app = MCPServer(name="text-server")


@app.tool()
def greet(name: str) -> str:
    """Return a greeting for the given name."""
    return f"Hello, {name}"


@app.tool()
def shout(text: str) -> str:
    """Return the text in uppercase."""
    return text.upper()


if __name__ == "__main__":
    asyncio.run(app.run_stdio_async())
