---
name: linkedin-sync
description: Fetch saved LinkedIn posts, analyze them and write them as notes into the Obsidian vault. Use for "LinkedIn sync", "analyze LinkedIn", "process saved posts", "new LinkedIn posts into Obsidian".
---

# LinkedIn → Obsidian

Orchestrates the pipeline. Always use the project venv (`.venv/`), invoked as `$PY -X utf8 …`:
`PY=.venv/Scripts/python.exe` (Windows) or `PY=.venv/bin/python` (macOS/Linux).

## Steps

1. **Clarify the time range.** If the user did not give one → `3m`. Formats: `3m`, `90d`, `2w`, `2026-08-01..2026-11-15`.
2. **Show status:** `$PY -X utf8 -m li_insights status`
3. **Prepare** (fetch list, enrich content, download images):
   `$PY -X utf8 -m li_insights prepare --source dma --range <range> --limit 10`
   - If the API reports "not processed yet" → tell the user and continue with `--source manual` (URLs in `data/manual_urls.txt`) if available.
   - Do not set `--limit` above 10 (token and runtime budget); with more posts, work in several rounds.
4. **Analyze:** `$PY -X utf8 -m li_insights pending` returns one post as JSON per line.
   Apply the **post-analysis** skill to each post → writes `data/analysis/<activity_id>.json`.
5. **Publish:** `$PY -X utf8 -m li_insights publish` → writes notes to `<vault>/Posts/<year>/`.
6. **Report to the user** (short): number of new notes, which were marked as outdated, proposed new topics (status: proposed) to confirm for `config/topics.yaml`.

## Rules

- Never re-analyze posts with status `written` – unless the user asks for it (`$PY -m li_store reset <id>`).
- Do not hide failures (no content retrievable): list them with their URL in the report.
- Never print the access token from `.env`.
