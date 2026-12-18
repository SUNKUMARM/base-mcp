"""
MCP Concept: ROOTS
------------------
What are Roots?
- Roots are the workspace folders / URIs that the CLIENT gives the SERVER
  permission to access (for example: `file:///D:/projects/my-app`).
- Instead of the server guessing paths or reading anywhere on disk,
  it calls `ctx.session.list_roots()` to stay inside approved boundaries.

Real-time Scenario:
- A Project File Counter tool:
  It asks the client for approved workspace roots and counts `.py` files
  only inside those authorized folders.
"""

from pathlib import Path
from urllib.parse import unquote, urlparse

from mcp.server.mcpserver import Context, MCPServer

mcp = MCPServer("workspace-roots-server")


def _uri_to_path(uri: str) -> Path | None:
    """Convert a file:// URI to a local Path."""
    parsed = urlparse(str(uri))
    if parsed.scheme != "file":
        return None
    path_str = unquote(parsed.path)
    # On Windows, file:///D:/folder parses as /D:/folder -> strip leading slash
    if len(path_str) >= 3 and path_str[0] == "/" and path_str[2] == ":":
        path_str = path_str[1:]
    return Path(path_str)


@mcp.tool()
async def count_python_files_in_roots(ctx: Context) -> dict:
    """List client-approved roots and count .py files inside each root."""
    roots_result = await ctx.session.list_roots()

    summary = []
    for root in roots_result.roots:
        local_path = _uri_to_path(str(root.uri))
        if local_path and local_path.exists():
            py_count = len(list(local_path.glob("*.py")))
            summary.append(
                {
                    "name": root.name or local_path.name,
                    "path": str(local_path),
                    "python_files": py_count,
                }
            )
        else:
            summary.append({"name": root.name, "uri": str(root.uri), "status": "unavailable"})

    return {"approved_roots": summary}


if __name__ == "__main__":
    mcp.run()
