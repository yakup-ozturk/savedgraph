# Technical details

![Pipeline](../assets/pipeline.svg)

## Commands

```bash
python start.py                          # last 3 months (default from config/settings.yaml)
python start.py --range 1m --rounds 3    # last month, 3 × 10 posts
python start.py --range 2026-08-01..2026-09-30
python start.py --rounds all             # until the time range is complete (Ctrl+C aborts)
python start.py --source urls            # links from data/manual_urls.txt instead of the API
python start.py --source demo            # sample data, no LinkedIn and no Claude needed
python start.py --status                 # only show progress
python start.py --check                  # is the LinkedIn API ready (token valid, data processed)?
```

Single steps: `python -X utf8 -m li_insights prepare | analyze | publish | status`.
After changing `config/topics.yaml`: `python -X utf8 -m li_obsidian refresh`.

Interactively in Claude Code: *"Sync my saved LinkedIn posts from the last 2 months."* For this the repo ships skills (`.claude/skills/`) and an MCP server (`.mcp.json`).

## Configuration

| File | Purpose |
|---|---|
| `.env` | `LI_ACCESS_TOKEN`, `VAULT_PATH` (template: `.env.example`) |
| `config/settings.yaml` | defaults for `start.py`, `analysis_language` |
| `config/topics.yaml` | topic ontology |
| `config/profile.md` | optional personal context for the learnings (template: `profile.example.md`) |

## Architecture

| Package | Purpose |
|---|---|
| `li_core` | models, activity ID → date, time ranges, config |
| `li_source` | list of saved posts: `dma` · `manual` · `dummy` |
| `li_content` | text, author and images from the public view (with cache) |
| `li_media` | images → `<vault>/Assets/linkedin` |
| `li_store` | SQLite status `new → fetched → written` |
| `li_obsidian` | post, author and topic notes, dashboard, ontology |
| `li_mcp` | MCP server: `li_list_saved`, `li_get_post`, `li_download_media` |
| `apps/cli` | `li_insights` CLI |

| Skill | Purpose |
|---|---|
| `linkedin-sync` | runs the pipeline |
| `post-analysis` | summary, image, key message, learnings, topics → JSON |
| `tech-currency-check` | currency check via web search, sources required |
| `obsidian-note` | vault conventions |

Tests: `python -X utf8 -m pytest packages -q`

## Privacy & notes

- Reads only the saved posts of **your** account.
- Saved posts are third-party content. `data/` and the vault are gitignored – **do not publish your vault.**
- `.env` with the token is gitignored.
- Content is fetched from the public view with pauses, limits and without login. This may still touch the [LinkedIn User Agreement](https://www.linkedin.com/legal/user-agreement) – private use only and at your own risk.
- Not affiliated with LinkedIn, Microsoft, Obsidian or Anthropic.
