import pytest

from li_mcp import tools
from li_source import DummySource


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("LI_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("VAULT_PATH", str(tmp_path / "vault"))


def test_list_get_download_flow(tmp_path):
    items = tools.list_saved("2000-01-01..2100-01-01", source="dummy")
    assert len(items) == 5 and not items[0]["cached"]

    post = tools.get_post(items[0]["url"], fetcher="dummy")
    assert post["author"] and post["text"]
    assert tools.list_saved("2000-01-01..2100-01-01", source="dummy")[0]["cached"]

    media = tools.download_media(post["activity_id"])
    assert media["local_images"] and (tmp_path / "vault" / media["local_images"][0]).exists()


def test_download_requires_cache():
    assert "error" in tools.download_media("123")


def test_server_registers_exactly_three_tools():
    pytest.importorskip("mcp")
    import asyncio

    from li_mcp.server import mcp
    names = {t.name for t in asyncio.run(mcp.list_tools())}
    assert names == {"li_list_saved", "li_get_post", "li_download_media"}
