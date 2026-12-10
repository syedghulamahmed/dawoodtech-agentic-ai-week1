"""Smoke-test the MCP server over Streamable HTTP."""
from __future__ import annotations

import asyncio
import sys

from mcp import Client


async def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/mcp"
    async with Client(url) as client:
        tools = await client.list_tools()
        print("Tools:", ", ".join(tool.name for tool in tools.tools))
        result = await client.call_tool("search_docs", {"query": "agent loop", "k": 3})
        print("search_docs:", result.structured_content or result.content)
        await client.call_tool(
            "add_note",
            {"title": "Week 3 smoke test", "content": "MCP client connected successfully."},
        )
        notes = await client.call_tool("list_notes", {"limit": 5})
        print("list_notes:", notes.structured_content or notes.content)


if __name__ == "__main__":
    asyncio.run(main())
