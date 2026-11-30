"""Gemeinsame Helfer: Pfade, Token, DMA-Requests, JSON-IO."""
import json
import logging
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DMA_VERSION = "202312"  # DMA-Endpunkte akzeptieren nur diese Version

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("li")


def env(key: str) -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{key}="):
            return line.split("=", 1)[1].strip()
    raise KeyError(f"{key} fehlt in .env")


def dma_get(path: str) -> dict:
    """GET gegen api.linkedin.com/rest/...; wirft urllib.error.HTTPError weiter."""
    req = urllib.request.Request(f"https://api.linkedin.com/rest/{path}", headers={
        "Authorization": f"Bearer {env('LI_ACCESS_TOKEN')}",
        "LinkedIn-Version": DMA_VERSION,
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
