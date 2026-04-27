from __future__ import annotations

from typing import Any

from mcp.types import Tool


async def get_items(client, arguments: dict[str, Any]) -> dict[str, Any]:
    filters: list[str] = []
    item_code = arguments.get("item_code")
    item_name = arguments.get("item_name")
    item_group = arguments.get("item_group")
    top = int(arguments.get("top", 20))

    if item_code:
        filters.append(f"ItemCode eq '{item_code}'")
    if item_name:
        filters.append(f"contains(ItemName, '{item_name}')")
    if item_group is not None:
        filters.append(f"ItemsGroupCode eq {int(item_group)}")

    params = {
        "$select": "ItemCode,ItemName,ItemsGroupCode,InventoryItem,SalesItem,PurchaseItem",
        "$top": top,
    }
    if filters:
        params["$filter"] = " and ".join(filters)

    return await client.get("Items", **params)


async def get_item_by_code(client, arguments: dict[str, Any]) -> dict[str, Any]:
    item_code = arguments["item_code"]
    return await client.get(f"Items('{item_code}')")


async def get_stock_levels(client, arguments: dict[str, Any]) -> dict[str, Any]:
    filters: list[str] = []
    item_code = arguments.get("item_code")
    warehouse_code = arguments.get("warehouse_code")

    if item_code:
        filters.append(f"ItemCode eq '{item_code}'")
    if warehouse_code:
        filters.append(f"WarehouseCode eq '{warehouse_code}'")

    params = {
        "$select": "ItemCode,WarehouseCode,InStock,Committed,Ordered,MinStock,MaxStock",
    }
    if filters:
        params["$filter"] = " and ".join(filters)

    return await client.get("ItemWarehouseInfoCollection", **params)


INVENTORY_TOOLS = [
    {
        "name": "get_items",
        "handler": get_items,
        "tool": Tool(
            name="get_items",
            description="Obtiene articulos con filtros opcionales.",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_code": {"type": "string"},
                    "item_name": {"type": "string"},
                    "item_group": {"type": "integer"},
                    "top": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
                },
                "additionalProperties": False,
            },
        ),
    },
    {
        "name": "get_item_by_code",
        "handler": get_item_by_code,
        "tool": Tool(
            name="get_item_by_code",
            description="Obtiene un articulo por su ItemCode.",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_code": {"type": "string"},
                },
                "required": ["item_code"],
                "additionalProperties": False,
            },
        ),
    },
    {
        "name": "get_stock_levels",
        "handler": get_stock_levels,
        "tool": Tool(
            name="get_stock_levels",
            description="Obtiene niveles de inventario por articulo y almacen.",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_code": {"type": "string"},
                    "warehouse_code": {"type": "string"},
                },
                "additionalProperties": False,
            },
        ),
    },
]
