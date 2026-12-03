from mcp.server.fastmcp import FastMCP
from app import Inquiry, ask

mcp = FastMCP("Synthetic public-health policies")


@mcp.tool()
def search_demo_policy(question: str) -> dict:
    """Return a synthetic policy excerpt and its source ID."""
    return ask(Inquiry(question=question)).model_dump()


if __name__ == "__main__":
    mcp.run()
