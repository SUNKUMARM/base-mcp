"""
MCP Concept: SAMPLING
---------------------
What is Sampling?
- Normally, the Client/LLM calls the Server's tools.
- Sampling REVERSES this: the Server asks the Client to run an LLM completion
  on its behalf using `ctx.session.create_message(...)`.
- Why? So the MCP server does NOT need its own OpenAI/Gemini API key;
  it reuses the client's LLM! (Client usually asks user approval first.)

Real-time Scenario:
- A Server Log Analyzer tool:
  1. The tool reads raw production error logs.
  2. It uses Sampling to ask the client's LLM to classify severity & summarize.
  3. It returns the analyzed report.
"""

from mcp.server.mcpserver import Context, MCPServer
from mcp.types import SamplingMessage, TextContent

mcp = MCPServer("log-sampling-server")


@mcp.tool()
async def analyze_error_log(service: str, ctx: Context) -> dict:
    """Fetch recent error log and ask the client's LLM (via Sampling) to summarize it."""
    # Simulated raw log fetched from a monitoring system
    raw_log = (
        f"[{service}] 2026-12-18 18:40:12 ERROR ConnectionPoolExhausted: "
        "Max 50 DB connections reached; 14 checkout requests timed out."
    )

    # Server asks the Client's LLM to analyze the raw log
    result = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text=(
                        "Classify this log as LOW, MEDIUM, or CRITICAL and give a "
                        f"1-sentence action item:\n\n{raw_log}"
                    ),
                ),
            )
        ],
        max_tokens=150,
        system_prompt="You are a concise Site Reliability Engineer.",
    )

    analysis = (
        result.content.text
        if isinstance(result.content, TextContent)
        else str(result.content)
    )

    return {
        "service": service,
        "raw_log": raw_log,
        "llm_analysis": analysis,
    }


if __name__ == "__main__":
    mcp.run()
