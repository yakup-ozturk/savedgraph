"""MCP server with exactly three LinkedIn tools. Start: python -m li_mcp (stdio)."""
from mcp.server.mcpserver import MCPServer

from li_mcp import tools

mcp = MCPServer("linkedin")


@mcp.tool()
def li_list_saved(time_range: str = "3m", source: str = "dma") -> list[dict]:
    """Saved LinkedIn posts within a time range (by save date).

    time_range: '3m', '90d', '2w' or '2026-08-01..2026-11-15'.
    source: 'dma' (LinkedIn API), 'manual' (data/manual_urls.txt) or 'dummy' (test data).
    Returns url, saved_at, activity_id and whether the content is already cached.
    """
    return tools.list_saved(time_range, source)


@mcp.tool()
def li_get_post(url_or_id: str, fetcher: str = "public") -> dict:
    """Author, text, image URLs and publication date of a post (from cache or the public view).

    url_or_id: post URL or activity ID. fetcher: 'public' or 'dummy'.
    """
    return tools.get_post(url_or_id, fetcher)


@mcp.tool()
def li_download_media(activity_id: str) -> dict:
    """Downloads the images of a cached post into <vault>/Assets/linkedin and returns the vault paths."""
    return tools.download_media(activity_id)


def main() -> None:
    mcp.run()
