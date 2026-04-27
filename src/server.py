import asyncio
import json
from typing import Any

from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from sap_client import SAPClient
from tools import TOOL_DEFINITIONS, TOOL_REGISTRY

load_dotenv()

app = Server("sap-b1")
client = SAPClient()


@app.list_tools()
async def list_tools() -> list[Tool]:
    return TOOL_DEFINITIONS


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any] | None):
    handler = TOOL_REGISTRY.get(name)
    if handler is None:
        raise ValueError(f"Unknown tool: {name}")

    try:
        result = await handler(client, arguments or {})
    except Exception as exc:
        error_payload = {"ok": False, "error": str(exc)}
        return [TextContent(type="text", text=json.dumps(error_payload, ensure_ascii=False, indent=2))]

    return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2, default=str))]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
