"""
MCP Concept: PROMPTS
--------------------
What is a Prompt?
- Prompts are REUSABLE prompt templates defined by the server.
- The user (or client app) can select a prompt, fill in its arguments,
  and send the generated prompt to the LLM.
- Think of them as slash-commands or saved message templates.

Real-time Scenario:
- A Customer Support & Incident Triage server providing:
  1. `draft_refund_reply`: builds a polite customer reply for a delayed order.
  2. `incident_summary`: builds a structured prompt to summarize a production bug.
"""

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("support-prompts-server")


@mcp.prompt()
def draft_refund_reply(customer_name: str, order_id: str, delay_days: int) -> str:
    """Generate a polite customer support reply template for a delayed order."""
    return (
        f"Write a polite, empathetic email to {customer_name} regarding order {order_id}. "
        f"Explain that the shipment is delayed by {delay_days} days due to weather, "
        "and offer a 10% discount code SORRY10 for their next purchase."
    )


@mcp.prompt()
def incident_summary(service_name: str, error_log: str) -> str:
    """Generate a structured prompt to analyze a production error log."""
    return (
        f"You are an SRE. Analyze this error from service '{service_name}':\n\n"
        f"{error_log}\n\n"
        "Provide:\n"
        "1. Root cause\n"
        "2. Immediate mitigation\n"
        "3. Permanent fix"
    )


if __name__ == "__main__":
    mcp.run()
