# savedgraph

Saved LinkedIn posts → analysis (Claude Code) → linked notes in an Obsidian vault (path: `VAULT_PATH` in `.env` or `vault_path` in `config/settings.yaml`).

## Environment
- Python ≥ 3.11 in `.venv/` (all packages installed in editable mode via `pip install -r requirements.txt`). Always use `-X utf8`.
- `$PY` = `.venv/Scripts/python.exe` (Windows) or `.venv/bin/python`.
- Secrets in `.env` (`LI_ACCESS_TOKEN`, `LI_CLIENT_ID`, `VAULT_PATH`) – never print or commit them. Template: `.env.example`.
- `data/` (gitignored): `posts/` content cache, `analysis/` analyses, `state.sqlite` status, `manual_urls.txt`.
- Optional `config/profile.md` (gitignored): personal context for the analysis.

## Architecture
Packages under `packages/`, each runnable on its own (`python -m <package>`) with its own tests + dummy data. Dependencies only point towards `li_core`.

| Package | Purpose |
|---|---|
| `li_core` | models (`SavedItem`, `Post`, `Analysis`), IDs → date, time range parser, config |
| `li_source` | list of saved posts: `dma` (API), `manual`, `dummy` |
| `li_content` | author/text/images per post: `public` (public view, 5–10 s pause), `dummy`; cache |
| `li_media` | images to `<vault>/Assets/linkedin` |
| `li_store` | SQLite status new → fetched → written |
| `li_obsidian` | post/author/topic notes, dashboard, ontology from `config/topics.yaml` |
| `li_mcp` | MCP server (`.mcp.json`): `li_list_saved`, `li_get_post`, `li_download_media` |
| `apps/cli` | `li_insights`: `run`, `prepare`, `analyze`, `pending`, `publish`, `status`, `demo` |

Claude Code does the analysis via skills (`.claude/skills/`): **linkedin-sync** (flow) → **post-analysis** → **tech-currency-check**; **obsidian-note** for vault conventions.

## Commands
- Tests: `$PY -X utf8 -m pytest packages -q`
- Demo: `$PY -X utf8 start.py --source demo`
- API status: `$PY -X utf8 scripts/probe_dma.py`

## LinkedIn DMA API (verified)
- Only the header `LinkedIn-Version: 202312` works (others → 426).
- Saved posts = domain `ACTOR_SAVE_ITEM`, rows `{"savedItem": "<url>", "CreatedTime": "YYYY-MM-DD HH:MM:SS"}` (URL + date only, no content).
- 404 "No data found" = end of pages or domain not processed yet.
- The changelog (`fetch_changelog.py`) keeps events for 28 days only.

## Conventions
- Keep runs small (`--limit 10`), no long blocking commands.
- `scripts/` holds the first API probing scripts; new logic belongs in the packages.
- All code, comments, docs and vault output are in English.
