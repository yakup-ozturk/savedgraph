"""MCP-Server mit genau drei LinkedIn-Tools. Start: python -m li_mcp (stdio)."""
from mcp.server.mcpserver import MCPServer

from li_mcp import tools

mcp = MCPServer("linkedin")


@mcp.tool()
def li_list_saved(time_range: str = "3m", source: str = "dma") -> list[dict]:
    """Gespeicherte LinkedIn-Posts im Zeitraum (nach Speicherdatum).

    time_range: '3m', '90d', '2w' oder '2026-08-01..2026-11-15'.
    source: 'dma' (LinkedIn-API), 'manual' (data/manual_urls.txt) oder 'dummy' (Testdaten).
    Liefert url, saved_at, activity_id und ob der Inhalt schon gecacht ist.
    """
    return tools.list_saved(time_range, source)


@mcp.tool()
def li_get_post(url_or_id: str, fetcher: str = "public") -> dict:
    """Autor, Text, Bild-URLs und Veröffentlichungsdatum eines Posts (aus Cache oder öffentlicher Ansicht).

    url_or_id: Post-URL oder Activity-ID. fetcher: 'public' oder 'dummy'.
    """
    return tools.get_post(url_or_id, fetcher)


@mcp.tool()
def li_download_media(activity_id: str) -> dict:
    """Lädt die Bilder eines gecachten Posts nach <Vault>/Assets/linkedin und gibt die Vault-Pfade zurück."""
    return tools.download_media(activity_id)


def main() -> None:
    mcp.run()
