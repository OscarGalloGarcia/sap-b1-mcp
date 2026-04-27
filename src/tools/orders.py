from __future__ import annotations

from typing import Any

from mcp.types import Tool


def _build_date_filters(arguments: dict[str, Any], field_name: str = "DocDate") -> list[str]:
    filters: list[str] = []
    from_date = arguments.get("from_date")
    to_date = arguments.get("to_date")

    if from_date:
        filters.append(f"{field_name} ge '{from_date}'")
    if to_date:
        filters.append(f"{field_name} le '{to_date}'")
    return filters


async def get_sales_orders(client, arguments: dict[str, Any]) -> dict[str, Any]:
    filters = _build_date_filters(arguments)
    doc_num = arguments.get("doc_num")
    card_code = arguments.get("card_code")
    top = int(arguments.get("top", 20))

    if doc_num is not None:
        filters.append(f"DocNum eq {int(doc_num)}")
    if card_code:
        filters.append(f"CardCode eq '{card_code}'")

    params = {
        "$select": "DocEntry,DocNum,CardCode,CardName,DocDate,DocDueDate,DocumentStatus,DocTotal",
        "$top": top,
        "$orderby": "DocDate desc",
    }
    if filters:
        params["$filter"] = " and ".join(filters)

    return await client.get("Orders", **params)


async def get_purchase_orders(client, arguments: dict[str, Any]) -> dict[str, Any]:
    filters = _build_date_filters(arguments)
    doc_num = arguments.get("doc_num")
    card_code = arguments.get("card_code")
    top = int(arguments.get("top", 20))

    if doc_num is not None:
        filters.append(f"DocNum eq {int(doc_num)}")
    if card_code:
        filters.append(f"CardCode eq '{card_code}'")

    params = {
        "$select": "DocEntry,DocNum,CardCode,CardName,DocDate,DocDueDate,DocumentStatus,DocTotal",
        "$top": top,
        "$orderby": "DocDate desc",
    }
    if filters:
        params["$filter"] = " and ".join(filters)

    return await client.get("PurchaseOrders", **params)


async def create_sales_order(client, arguments: dict[str, Any]) -> dict[str, Any]:
    card_code = arguments["card_code"]
    doc_date = arguments["doc_date"]
    doc_due_date = arguments["doc_due_date"]
    lines = arguments["document_lines"]

    document_lines = []
    for line in lines:
        document_lines.append(
            {
                "ItemCode": line["item_code"],
                "Quantity": line["quantity"],
                "Price": line["price"],
            }
        )

    payload = {
        "CardCode": card_code,
        "DocDate": doc_date,
        "DocDueDate": doc_due_date,
        "DocumentLines": document_lines,
    }
    return await client.post("Orders", payload)


_common_order_properties = {
    "doc_num": {"type": "integer"},
    "card_code": {"type": "string"},
    "from_date": {"type": "string", "description": "Fecha inicial YYYY-MM-DD"},
    "to_date": {"type": "string", "description": "Fecha final YYYY-MM-DD"},
    "top": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
}

ORDER_TOOLS = [
    {
        "name": "get_sales_orders",
        "handler": get_sales_orders,
        "tool": Tool(
            name="get_sales_orders",
            description="Obtiene ordenes de venta con filtros opcionales.",
            inputSchema={
                "type": "object",
                "properties": _common_order_properties,
                "additionalProperties": False,
            },
        ),
    },
    {
        "name": "get_purchase_orders",
        "handler": get_purchase_orders,
        "tool": Tool(
            name="get_purchase_orders",
            description="Obtiene ordenes de compra con filtros opcionales.",
            inputSchema={
                "type": "object",
                "properties": _common_order_properties,
                "additionalProperties": False,
            },
        ),
    },
    {
        "name": "create_sales_order",
        "handler": create_sales_order,
        "tool": Tool(
            name="create_sales_order",
            description="Crea una orden de venta en SAP Business One.",
            inputSchema={
                "type": "object",
                "properties": {
                    "card_code": {"type": "string"},
                    "doc_date": {"type": "string", "description": "Fecha del documento YYYY-MM-DD"},
                    "doc_due_date": {"type": "string", "description": "Fecha compromiso YYYY-MM-DD"},
                    "document_lines": {
                        "type": "array",
                        "minItems": 1,
                        "items": {
                            "type": "object",
                            "properties": {
                                "item_code": {"type": "string"},
                                "quantity": {"type": "number"},
                                "price": {"type": "number"},
                            },
                            "required": ["item_code", "quantity", "price"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["card_code", "doc_date", "doc_due_date", "document_lines"],
                "additionalProperties": False,
            },
        ),
    },
]
