"""
MCP Concept: AUTHORIZATION (Auth)
---------------------------------
What is Authorization in MCP?
- When an MCP server is exposed over HTTP (e.g., `streamable-http`), you don't
  want random users calling sensitive tools.
- MCP uses OAuth 2.1 Bearer Tokens (`Authorization: Bearer <token>`).
- You attach a `TokenVerifier` and `AuthSettings` to `MCPServer`.
  Every incoming HTTP request is verified before any tool runs.

Real-time Scenario:
- A Company HR / Payroll MCP Server:
  Only requests with a valid token containing the `hr:read` scope can
  look up employee leave balances.
"""

import time
from pydantic import AnyHttpUrl
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import Context, MCPServer

# Simulated token store (in production, verify a real JWT or call an OAuth introspection endpoint)
VALID_TOKENS = {
    "demo-hr-token-123": {
        "client_id": "hr-dashboard-app",
        "scopes": ["hr:read"],
        "subject": "emp-42",
    }
}

LEAVE_BALANCES = {
    "emp-42": {"annual_days_left": 12, "sick_days_left": 5},
}


class SimpleTokenVerifier(TokenVerifier):
    """Verifies incoming Bearer tokens against our token store."""

    async def verify_token(self, token: str) -> AccessToken | None:
        record = VALID_TOKENS.get(token)
        if not record:
            return None  # Invalid token -> MCP middleware returns HTTP 401

        return AccessToken(
            token=token,
            client_id=record["client_id"],
            scopes=record["scopes"],
            subject=record["subject"],
            expires_at=int(time.time()) + 3600,
        )


mcp = MCPServer(
    "hr-auth-server",
    token_verifier=SimpleTokenVerifier(),
    auth=AuthSettings(
        issuer_url=AnyHttpUrl("https://auth.example.com"),
        resource_server_url=AnyHttpUrl("http://127.0.0.1:8000/mcp"),
        required_scopes=["hr:read"],
        validate_token_resource=False,  # True in prod when tokens carry `aud`
    ),
)


@mcp.tool()
def get_my_leave_balance(employee_id: str, ctx: Context) -> dict:
    """Return leave balance for an employee (requires valid Bearer token)."""
    balance = LEAVE_BALANCES.get(employee_id)
    if not balance:
        return {"error": f"Employee {employee_id} not found"}
    return {"employee_id": employee_id, **balance}


if __name__ == "__main__":
    # Auth middleware runs on HTTP transports (streamable-http / sse)
    mcp.run(transport="streamable-http")
