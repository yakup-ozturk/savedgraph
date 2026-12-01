# Technik

![Pipeline](../assets/pipeline.svg)

## Befehle

```bash
python start.py                          # letzte 3 Monate (Standard aus config/settings.yaml)
python start.py --zeitraum 1m --runden 3 # letzter Monat, 3 × 10 Posts
python start.py --zeitraum 2026-08-01..2026-09-30
python start.py --runden alle            # bis der Zeitraum komplett ist (Strg+C bricht ab)
python start.py --quelle urls            # Links aus data/manual_urls.txt statt API
python start.py --quelle demo            # Beispieldaten, ohne LinkedIn und ohne Claude
python start.py --status                 # nur Fortschritt anzeigen
```

Einzelschritte: `python -X utf8 -m li_insights prepare | analyze | publish | status`.
Nach Änderungen an `config/topics.yaml`: `python -X utf8 -m li_obsidian refresh`.

Interaktiv in Claude Code: *„Synchronisiere meine gespeicherten LinkedIn-Posts der letzten 2 Monate.“* Dafür bringt das Repo Skills (`.claude/skills/`) und einen MCP-Server (`.mcp.json`) mit.

## Architektur

| Paket | Aufgabe |
|---|---|
| `li_core` | Modelle, Activity-ID → Datum, Zeiträume, Config |
| `li_source` | Liste gespeicherter Posts: `dma` · `manual` · `dummy` |
| `li_content` | Text, Autor und Bilder aus der öffentlichen Ansicht (mit Cache) |
| `li_media` | Bilder → `<Vault>/Assets/linkedin` |
| `li_store` | SQLite-Status `new → fetched → written` |
| `li_obsidian` | Post-, Autoren- und Themennotizen, Dashboard, Ontologie |
| `li_mcp` | MCP-Server: `li_list_saved`, `li_get_post`, `li_download_media` |
| `apps/cli` | `li_insights`-CLI |

| Skill | Aufgabe |
|---|---|
| `linkedin-sync` | steuert die Pipeline |
| `post-analysis` | Zusammenfassung, Bild, Kernaussage, Learnings, Themen → JSON |
| `tech-currency-check` | Aktualität per Websuche, mit Quellenpflicht |
| `obsidian-note` | Vault-Konventionen |

Tests: `python -X utf8 -m pytest packages -q`

## Datenschutz & Hinweise

- Liest nur die gespeicherten Posts **deines** Kontos.
- Gespeicherte Posts sind Inhalte Dritter. `data/` und der Vault sind gitignored. **Veröffentliche deinen Vault nicht.**
- `.env` mit dem Token ist gitignored.
- Die Inhalte kommen aus der öffentlichen Ansicht, mit Pausen und Limits und ohne Login. Das kann trotzdem die [LinkedIn-Nutzungsbedingungen](https://www.linkedin.com/legal/user-agreement) berühren. Nutzung nur privat und auf eigene Verantwortung.
- Steht in keiner Verbindung zu LinkedIn, Microsoft, Obsidian oder Anthropic.
