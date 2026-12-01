# Setting up Obsidian

![Knowledge graph](../assets/knowledge-graph.svg)

1. Install [Obsidian](https://obsidian.md/download) (free, Windows/macOS/Linux).
2. **Choose a vault folder** – an existing vault or a new, empty folder. Put its absolute path into `.env` as `VAULT_PATH`. Without it, `./vault` inside the project folder is used.
3. In Obsidian choose **"Open folder as vault"**. To try it out you can also open `demo/LinkedinDemo` (created by `python start.py --source demo`).
4. **Install Dataview:** *Settings → Community plugins → Turn off restricted mode → Browse → "Dataview" → Install → Enable.* Without Dataview the dashboard and author pages stay empty.
5. Open `_Dashboards/Overview.md`.
6. Optional: in the **graph view** (`Ctrl/Cmd + G`) filter by `tag:#linkedin` and color groups, e.g. `tag:#status/outdated` in red.

## Vault structure

```
<vault>/
├── Posts/2026/<date> – <author> – <title>.md   # one note per post
├── Authors/<name>.md                           # Dataview list of all posts by this person
├── Topics/<topic>.md                           # parent/child topics, aliases, posts with key message
├── Assets/linkedin/<id>_1.png                  # images
└── _Dashboards/Overview.md                     # latest, outdated, per topic, open learnings
```

## A post note

```markdown
---
author: "[[David Test]]"
posted: "2026-08-28"
topics: ["[[AI Agents]]", "[[LangChain]]"]
status: "outdated"
successor: "LangGraph"
tags: ["linkedin", "ai-agents", "langchain", "status/outdated"]
---
# LangChain AgentExecutor tutorial
## Summary · What the image shows · Key message
## What I should learn
- [ ] Understand the ReAct principle
## Currency: 🔴 outdated → LangGraph (with sources)
## Original text
## My notes      ← kept on every run
```

## What is preserved

| File | On a new run |
|---|---|
| Post note | rewritten, the **My notes** section is kept |
| Author note | only created, never overwritten |
| Topic page | only the block between `li:auto:start` and `li:auto:end` is renewed, everything below is kept |

## Topic ontology

`config/topics.yaml` is a controlled vocabulary:

```yaml
- name: RAG
  parent: LLM
  aliases: [Retrieval Augmented Generation, Agentic RAG, GraphRAG]
```

Aliases are mapped to the canonical name. Posts get tags for their topics **and** all parent topics. Topics newly proposed by Claude show up with `status: proposed`. After changing the file: `python -X utf8 -m li_obsidian refresh`.

The language of summaries and learnings is set with `analysis_language` in `config/settings.yaml` (default: English).
