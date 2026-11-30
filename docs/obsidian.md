# Obsidian einrichten

![Wissensgraph](../assets/knowledge-graph.svg)

1. [Obsidian](https://obsidian.md/download) installieren (kostenlos, Windows/macOS/Linux).
2. **Vault-Ordner wählen**, entweder einen vorhandenen Vault oder einen neuen, leeren Ordner. Den absoluten Pfad als `VAULT_PATH` in `.env` eintragen. Ohne diese Angabe wird `./vault` im Projektordner verwendet.
3. In Obsidian **„Ordner als Vault öffnen“** wählen. Zum Ausprobieren eignet sich auch `demo/LinkedinDemo` (entsteht mit `python start.py --quelle demo`).
4. **Dataview installieren:** *Einstellungen → Community-Plugins → Eingeschränkten Modus deaktivieren → Durchsuchen → „Dataview“ → Installieren → Aktivieren.* Ohne Dataview bleiben Dashboard und Autorenseiten leer.
5. `_Dashboards/Übersicht.md` öffnen.
6. Optional: In der **Graph-Ansicht** (`Strg/Cmd + G`) nach `tag:#linkedin` filtern und Gruppen färben, z. B. `tag:#status/veraltet` rot.

## Aufbau des Vaults

```
<Vault>/
├── Posts/2026/<Datum> – <Autor> – <Titel>.md   # eine Notiz pro Post
├── Autoren/<Name>.md                           # Dataview-Liste aller Posts der Person
├── Themen/<Thema>.md                           # Ober-/Unterthemen, Synonyme, Posts mit Kernaussage
├── Assets/linkedin/<id>_1.png                  # Bilder
└── _Dashboards/Übersicht.md                    # neueste, veraltete, je Thema, offene Learnings
```

## Eine Post-Notiz

```markdown
---
autor: "[[David Test]]"
gepostet: "2026-08-28"
themen: ["[[KI-Agenten]]", "[[LangChain]]"]
status: "veraltet"
nachfolger: "LangGraph"
tags: ["linkedin", "ki-agenten", "langchain", "status/veraltet"]
---
# LangChain AgentExecutor Tutorial
## Zusammenfassung · Was das Bild zeigt · Kernaussage
## Was ich daraus lernen sollte
- [ ] ReAct-Grundprinzip verstehen
## Aktualität: 🔴 veraltet → LangGraph (mit Quellen)
## Originaltext
## Meine Notizen      ← bleibt bei jedem Lauf erhalten
```

## Was erhalten bleibt

| Datei | Bei erneutem Lauf |
|---|---|
| Post-Notiz | wird neu geschrieben, der Abschnitt **Meine Notizen** bleibt |
| Autorennotiz | wird nur angelegt, nie überschrieben |
| Themenseite | nur der Block zwischen `li:auto:start` und `li:auto:end` wird erneuert, alles darunter bleibt |

## Themen-Ontologie

`config/topics.yaml` ist ein kontrolliertes Vokabular:

```yaml
- name: RAG
  parent: LLM
  aliases: [Retrieval Augmented Generation, Agentic RAG, GraphRAG]
```

Synonyme werden auf den kanonischen Namen abgebildet. Posts erhalten Tags für ihre Themen **und** alle Oberthemen. Themen, die Claude neu vorschlägt, erscheinen mit `status: vorschlag`. Nach Änderungen an der Datei: `python -X utf8 -m li_obsidian refresh`.
