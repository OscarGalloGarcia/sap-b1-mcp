from .business_partners import BUSINESS_PARTNER_TOOLS
from .inventory import INVENTORY_TOOLS
from .invoices import INVOICE_TOOLS
from .orders import ORDER_TOOLS

TOOL_SPECS = [
    *BUSINESS_PARTNER_TOOLS,
    *ORDER_TOOLS,
    *INVOICE_TOOLS,
    *INVENTORY_TOOLS,
]

TOOL_REGISTRY = {spec["name"]: spec["handler"] for spec in TOOL_SPECS}
TOOL_DEFINITIONS = [spec["tool"] for spec in TOOL_SPECS]
