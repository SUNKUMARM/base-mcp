"""
MCP Concept: RESOURCES
----------------------
What is a Resource?
- Resources are READ-ONLY data that the server exposes to the client/LLM
  (like GET endpoints in REST, or files/records you can read).
- Unlike Tools (which DO actions), Resources just PROVIDE context/data.

Real-time Scenario:
- An E-Commerce Support Server exposing:
  1. Static resource: `store://policy` -> return/refund policy text.
  2. Dynamic resource template: `store://orders/{order_id}` -> live order status.
"""

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("ecommerce-resources-server")

# Simulated live order database
ORDERS = {
    "ORD-101": {"status": "Shipped", "eta": "2026-12-20", "total": 49.99},
    "ORD-102": {"status": "Processing", "eta": "2026-12-22", "total": 129.00},
}


# 1. Static Resource (fixed URI)
@mcp.resource("store://policy")
def get_return_policy() -> str:
    """Provide the store's return and refund policy."""
    return (
        "Return Policy: Items can be returned within 30 days of delivery "
        "in original packaging. Refunds are processed in 3-5 business days."
    )


# 2. Dynamic Resource Template (URI with parameter)
@mcp.resource("store://orders/{order_id}")
def get_order_details(order_id: str) -> dict:
    """Fetch live status for a specific order ID."""
    order = ORDERS.get(order_id)
    if not order:
        return {"error": f"Order {order_id} not found"}
    return {"order_id": order_id, **order}


if __name__ == "__main__":
    mcp.run()
