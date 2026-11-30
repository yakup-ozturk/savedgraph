---
name: obsidian-note
description: Konventionen des LinkedIn-Obsidian-Vaults (Ordner, Frontmatter, Themen, Dashboard). Verwenden, wenn Notizen im Vault angepasst, gesucht oder ausgewertet werden sollen oder der Nutzer Fragen zu seinen gespeicherten Posts stellt.
---

# Vault-Konventionen

Vault: Pfad aus `VAULT_PATH` (`.env`) bzw. `vault_path` (`config/settings.yaml`). Notizen werden von `li_obsidian` erzeugt – Format nicht von Hand abweichend schreiben.

## Ordner
| Ordner | Inhalt | Wer schreibt |
|---|---|---|
| `Posts/<Jahr>/` | eine Notiz pro Post: `<gepostet> – <Autor> – <Titel>.md` | Tool (überschreibt; Abschnitt **Meine Notizen** bleibt erhalten) |
| `Autoren/` | eine Notiz pro Autor mit Dataview-Liste seiner Posts | Tool legt an, danach Nutzer |
| `Themen/` | eine Notiz pro Thema: Block zwischen `li:auto:start/end` wird bei jedem Lauf aus Posts + `config/topics.yaml` neu erzeugt (Ober-/Unterthemen, Synonyme, Posts mit Kernaussage, Aktualität); `status: vorschlag` = noch nicht bestätigt | Tool (Block), Nutzer (unterhalb von `li:auto:end`) |
| `Assets/linkedin/` | Bilder `<activity_id>_<n>.<ext>` | Tool |
| `_Dashboards/Übersicht.md` | Dataview-Abfragen | Tool legt an |

## Frontmatter einer Post-Notiz
`urn, autor ([[Link]]), gepostet, gespeichert, themen ([[Links]]), status (aktuell|teilweise-veraltet|veraltet|unklar), nachfolger, quelle, tags`

## Fragen beantworten
Für Fragen wie "Was habe ich zu RAG gespeichert?" oder "Was ist veraltet?": im Ordner `Posts/` per Grep im Frontmatter suchen (z. B. `status: "veraltet"`, `[[RAG]]`) statt alle Notizen zu lesen.

## Neues Thema bestätigen
Notizen in `Themen/` mit `status: vorschlag` dem Nutzer zeigen; nach Bestätigung in `config/topics.yaml` eintragen (name, parent, aliases) und danach `python -X utf8 -m li_obsidian refresh` ausführen – das aktualisiert alle Themenseiten.
