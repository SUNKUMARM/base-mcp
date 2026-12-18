"""
MCP Concept: PING
-----------------
What is Ping?
- Ping is a lightweight health-check in the MCP protocol (`ctx.session.send_ping()`).
- Either side (client -> server, or server -> client) sends an empty ping request
  and expects an empty response back, proving the connection is alive.

Real-time Scenario:
- A Deployment / Long-Job Runner:
  Before starting a heavy database backup or deployment, the server pings
  the client to confirm the session is still responsive and measures latency.
"""

import time
from mcp.server.mcpserver import Context, MCPServer

mcp = MCPServer("health-ping-server")


@mcp.tool()
async def check_client_connection(ctx: Context) -> dict:
    """Ping the connected MCP client and measure round-trip latency."""
    start = time.perf_counter()

    # Sends an MCP `ping` request to the client and awaits EmptyResult
    await ctx.session.send_ping()

    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    return {
        "status": "alive",
        "client_latency_ms": latency_ms,
    }


if __name__ == "__main__":
    mcp.run()
