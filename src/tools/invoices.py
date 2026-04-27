from __future__ import annotations

from typing import Any

from mcp.types import Tool


async def get_invoices(client, arguments: dict[str, Any]) -> dict[str, Any]:
    filters: list[str] = []
    doc_num = arguments.get("doc_num")
    card_code = arguments.get("card_code")
    from_date = arguments.get("from_date")
    to_date = arguments.get("to_date")
    top = int(arguments.get("top", 20))

    if doc_num is not None:
        filters.append(f"DocNum eq {int(doc_num)}")
    if card_code:
        filters.append(f"CardCode eq '{card_code}'")
    if from_date:
        filters.append(f"DocDate ge '{from_date}'")
    if to_date:
        filters.append(f"DocDate le '{to_date}'")

    params = {
        "$select": "DocEntry,DocNum,CardCode,CardName,DocDate,DocDueDate,DocTotal,DocumentStatus",
        "$top": top,
        "$orderby": "DocDate desc",
    }
    if filters:
        params["$filter"] = " and ".join(filters)

    return await client.get("Invoices", **params)


INVOICE_TOOLS = [
    {
        "name": "get_invoices",
        "handler": get_invoices,
        "tool": Tool(
            name="get_invoices",
            description="Obtiene facturas con filtros opcionales.",
            inputSchema={
                "type": "object",
                "properties": {
                    "doc_num": {"type": "integer"},
                    "card_code": {"type": "string"},
                    "from_date": {"type": "string", "description": "Fecha inicial YYYY-MM-DD"},
                    "to_date": {"type": "string", "description": "Fecha final YYYY-MM-DD"},
                    "top": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
                },
                "additionalProperties": False,
            },
        ),
    }
]
