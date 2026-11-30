"""Projektpfade und Einstellungen (.env + config/settings.yaml), überschreibbar per Umgebungsvariable."""
import os
from functools import lru_cache
from pathlib import Path

import yaml

# packages/li_core/src/li_core/config.py -> Projektwurzel li-insights/
ROOT = Path(os.environ.get("LI_ROOT", Path(__file__).resolve().parents[4]))


def _dotenv() -> dict[str, str]:
    path = ROOT / ".env"
    if not path.exists():
        return {}
    pairs = (l.split("=", 1) for l in path.read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
    return {k.strip(): v.strip() for k, v in pairs}


def env(key: str, default: str = "") -> str:
    return os.environ.get(key) or _dotenv().get(key, default)


@lru_cache
def settings() -> dict:
    path = ROOT / "config" / "settings.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}


def data_dir() -> Path:
    return Path(env("LI_DATA_DIR") or ROOT / "data")


def vault_dir() -> Path:
    path = Path(env("VAULT_PATH") or settings().get("vault_path", ROOT / "vault")).expanduser()
    return path if path.is_absolute() else ROOT / path


def topics() -> list[dict]:
    path = ROOT / "config" / "topics.yaml"
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("topics", []) if path.exists() else []
