# savedgraph

Gespeicherte LinkedIn-Posts → Analyse (Claude Code) → vernetzte Notizen im Obsidian-Vault (Pfad: `VAULT_PATH` in `.env` bzw. `vault_path` in `config/settings.yaml`).

## Umgebung
- Python ≥ 3.11 in `.venv/` (alle Pakete editierbar installiert via `pip install -r requirements.txt`). Immer mit `-X utf8`.
- `$PY` = `.venv/Scripts/python.exe` (Windows) bzw. `.venv/bin/python`.
- Secrets in `.env` (`LI_ACCESS_TOKEN`, `LI_CLIENT_ID`, `VAULT_PATH`) – nie ausgeben oder committen. Vorlage: `.env.example`.
- `data/` (gitignored): `posts/` Inhalts-Cache, `analysis/` Analysen, `state.sqlite` Status, `manual_urls.txt`.
- Optional `config/profile.md` (gitignored): persönlicher Kontext für die Analyse.

## Architektur
Pakete unter `packages/`, jedes einzeln lauffähig (`python -m <paket>`) mit eigenen Tests + Dummy-Daten. Abhängigkeiten nur Richtung `li_core`.

| Paket | Aufgabe |
|---|---|
| `li_core` | Modelle (`SavedItem`, `Post`, `Analysis`), IDs → Datum, Zeitraum-Parser, Config |
| `li_source` | Liste gespeicherter Posts: `dma` (API), `manual`, `dummy` |
| `li_content` | Autor/Text/Bilder je Post: `public` (öffentliche Ansicht, 5–10 s Pause), `dummy`; Cache |
| `li_media` | Bilder nach `<Vault>/Assets/linkedin` |
| `li_store` | SQLite-Status new → fetched → written |
| `li_obsidian` | Post-/Autoren-/Themennotizen, Dashboard, Ontologie aus `config/topics.yaml` |
| `li_mcp` | MCP-Server (`.mcp.json`): `li_list_saved`, `li_get_post`, `li_download_media` |
| `apps/cli` | `li_insights`: `run`, `prepare`, `analyze`, `pending`, `publish`, `status`, `demo` |

Analyse macht Claude Code über Skills (`.claude/skills/`): **linkedin-sync** (Ablauf) → **post-analysis** → **tech-currency-check**; **obsidian-note** für Vault-Konventionen.

## Befehle
- Tests: `$PY -X utf8 -m pytest packages -q`
- Demo: `$PY -X utf8 -m li_insights demo --vault demo/LinkedinDemo`
- API-Status: `$PY -X utf8 scripts/probe_dma.py`

## LinkedIn-DMA-API (verifiziert)
- Nur Header `LinkedIn-Version: 202312` funktioniert (andere → 426).
- Gespeicherte Posts = Domain `ACTOR_SAVE_ITEM`, Zeilen `{"savedItem": "<url>", "CreatedTime": "YYYY-MM-DD HH:MM:SS"}` (nur URL + Datum, kein Inhalt).
- 404 "No data found" = Seitenende oder Domain noch nicht verarbeitet.
- Changelog (`fetch_changelog.py`) hält Events nur 28 Tage.

## Konventionen
- Läufe klein halten (`--limit 10`), keine langen blockierenden Befehle.
- `scripts/` enthält die ersten API-Prüfskripte; neue Logik gehört in die Pakete.
