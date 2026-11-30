---
name: linkedin-sync
description: Gespeicherte LinkedIn-Posts holen, analysieren und als Notizen in den Obsidian-Vault schreiben. Verwenden bei "LinkedIn sync", "LinkedIn analysieren", "gespeicherte Posts verarbeiten", "neue LinkedIn-Posts ins Obsidian".
---

# LinkedIn → Obsidian

Orchestriert die Pipeline. Python immer über die Projekt-venv (`.venv/`), Aufruf als `$PY -X utf8 …`:
`PY=.venv/Scripts/python.exe` (Windows) bzw. `PY=.venv/bin/python` (macOS/Linux).

## Ablauf

1. **Zeitraum klären.** Hat der Nutzer keinen genannt → `3m`. Formate: `3m`, `90d`, `2w`, `2026-08-01..2026-11-15`.
2. **Status zeigen:** `$PY -X utf8 -m li_insights status`
3. **Vorbereiten** (Liste holen, Inhalte anreichern, Bilder laden):
   `$PY -X utf8 -m li_insights prepare --source dma --range <zeitraum> --limit 10`
   - Meldet die API "noch nicht verarbeitet" → dem Nutzer sagen und mit `--source manual` (URLs in `data/manual_urls.txt`) weitermachen, falls vorhanden.
   - `--limit` nicht über 10 setzen (Token- und Laufzeitbudget); bei mehr Posts in mehreren Runden arbeiten.
4. **Analysieren:** `$PY -X utf8 -m li_insights pending` liefert je Zeile einen Post als JSON.
   Für jeden Post den Skill **post-analysis** anwenden → schreibt `data/analysis/<activity_id>.json`.
5. **Veröffentlichen:** `$PY -X utf8 -m li_insights publish` → schreibt Notizen nach `<Vault>/Posts/<Jahr>/`.
6. **Bericht an den Nutzer** (kurz): Anzahl neuer Notizen, welche als veraltet markiert wurden, vorgeschlagene neue Themen (status: vorschlag) zur Bestätigung für `config/topics.yaml`.

## Regeln

- Nie Posts erneut analysieren, die Status `written` haben – außer der Nutzer verlangt es (`$PY -m li_store reset <id>`).
- Fehlschläge (kein Inhalt abrufbar) nicht verschweigen: im Bericht mit URL auflisten.
- Den Access Token aus `.env` nie ausgeben.
