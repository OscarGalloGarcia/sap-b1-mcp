from __future__ import annotations

from typing import Any

from mcp.types import Tool


async def get_business_partners(client, arguments: dict[str, Any]) -> dict[str, Any]:
    filters: list[str] = []
    card_code = arguments.get("card_code")
    card_name = arguments.get("card_name")
    card_type = arguments.get("card_type")
    top = int(arguments.get("top", 20))

    if card_code:
        filters.append(f"CardCode eq '{card_code}'")
    if card_name:
        filters.append(f"contains(CardName, '{card_name}')")
    if card_type:
        filters.append(f"CardType eq '{card_type}'")

    params = {
        "$select": "CardCode,CardName,CardType,Phone1,Cellular,EmailAddress",
        "$top": top,
    }
    if filters:
        params["$filter"] = " and ".join(filters)

    return await client.get("BusinessPartners", **params)


BUSINESS_PARTNER_TOOLS = [
    {
        "name": "get_business_partners",
        "handler": get_business_partners,
        "tool": Tool(
            name="get_business_partners",
            description="Obtiene socios de negocio de SAP Business One con filtros opcionales.",
            inputSchema={
                "type": "object",
                "properties": {
                    "card_code": {"type": "string"},
                    "card_name": {"type": "string"},
                    "card_type": {"type": "string", "enum": ["C", "S", "L"]},
                    "top": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
                },
                "additionalProperties": False,
            },
        ),
    }
]
