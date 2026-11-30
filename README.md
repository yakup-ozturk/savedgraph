<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="savedgraph" width="460">
  </picture>
</p>

<h3 align="center">Gespeicherte LinkedIn-Posts → KI-Analyse → Wissensgraph in Obsidian</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/LinkedIn-DMA%20API-0A66C2" alt="LinkedIn DMA API">
  <img src="https://img.shields.io/badge/Analyse-Claude%20Code-D97757?logo=anthropic&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Output-Obsidian-7C3AED?logo=obsidian&logoColor=white" alt="Obsidian">
  <img src="https://img.shields.io/badge/Tests-36%20passed-2da44e?logo=pytest&logoColor=white" alt="Tests">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="MIT"></a>
</p>

```bash
pip install -r requirements.txt && python start.py --quelle demo
```

---

## Warum?

Gespeicherte Posts auf LinkedIn sind schwer wiederzufinden: Es gibt **keine Suche, keine Tags und keinen Export**, sie stehen **unverbunden** nebeneinander, und manches darin ist **längst veraltet**.
`savedgraph` macht daraus einen durchsuchbaren, verlinkten und auf Aktualität geprüften Wissensgraphen.

## So funktioniert's

<p align="center"><img src="assets/pipeline.svg" alt="Pipeline" width="100%"></p>

## Ergebnis

<p align="center"><img src="assets/knowledge-graph.svg" alt="Wissensgraph in Obsidian" width="85%"></p>

Jeder Post wird zu einer Notiz mit **Zusammenfassung, Bildbeschreibung, Kernaussage, Learnings als Checkliste, Themen und Aktualitätsstatus** (🟢 aktuell · 🟡 teilweise veraltet · 🔴 veraltet + Nachfolger + Quellen). Mehr dazu in [docs/obsidian.md](docs/obsidian.md).

## Voraussetzungen

| | | |
|---|---|---|
| ![](https://img.shields.io/badge/-Python%203.11%2B-3776AB?logo=python&logoColor=white) | Pipeline (`pyyaml`, `mcp`, `pytest`) | Pflicht |
| ![](https://img.shields.io/badge/-Claude%20Code-D97757?logo=anthropic&logoColor=white) | Analyse über `claude -p` · `npm i -g @anthropic-ai/claude-code` (Node.js ≥ 18) + Claude-Abo | Pflicht* |
| ![](https://img.shields.io/badge/-LinkedIn%20DMA%20API-0A66C2) | Konto in **EU/EWR/CH** + Developer-App + Token → [Anleitung](docs/linkedin-api.md) | Pflicht* |
| ![](https://img.shields.io/badge/-Obsidian%20%2B%20Dataview-7C3AED?logo=obsidian&logoColor=white) | Ansehen des Vaults → [Einrichtung](docs/obsidian.md) | empfohlen |

<sub>* nicht nötig für `--quelle demo`; ohne API funktioniert `--quelle urls` mit Links aus `data/manual_urls.txt`.</sub>

## LinkedIn-API in 4 Schritten

1. [App anlegen](https://www.linkedin.com/developers/apps) mit der Page **„Member Data Portability (Member) Default Company“**
2. Produkt **Member Data Portability API (Member)** anfordern
3. Im [Token Generator](https://www.linkedin.com/developers/tools/oauth/token-generator) Scope **`r_dma_portability_self_serve`** wählen → Token in `.env`
4. `python -X utf8 scripts/probe_dma.py`, bis `ACTOR_SAVE_ITEM ✅ bereit` erscheint

<p align="center"><img src="assets/obo-flow.svg" alt="On-behalf-of-Ablauf" width="80%"></p>

Die App greift **on behalf of** auf dein Konto zu: nur lesend, nur deine eigenen Daten, jederzeit widerrufbar. Details zu OBO, zu den API-Eigenheiten und dazu, warum der Inhalt aus der öffentlichen Ansicht kommt, stehen in [docs/linkedin-api.md](docs/linkedin-api.md).

## Installation

```bash
git clone https://github.com/<dein-account>/savedgraph.git && cd savedgraph
python -m venv .venv && .venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                                 # LI_ACCESS_TOKEN + VAULT_PATH eintragen
```

## Nutzung

```bash
python start.py                          # letzte 3 Monate (config/settings.yaml)
python start.py --zeitraum 1m --runden 3 # letzter Monat, 3 × 10 Posts
python start.py --runden alle            # bis der Zeitraum komplett ist
python start.py --status                 # nur Fortschritt
```

Oder interaktiv in Claude Code: *„Synchronisiere meine gespeicherten LinkedIn-Posts der letzten 2 Monate.“* Das Repo bringt dafür die Skills (`.claude/skills/`) und einen MCP-Server (`.mcp.json`) mit.

<details>
<summary><b>Architektur</b></summary>

| Paket | Aufgabe |
|---|---|
| `li_core` | Modelle, Activity-ID → Datum, Zeiträume, Config |
| `li_source` | Liste gespeicherter Posts: `dma` · `manual` · `dummy` |
| `li_content` | Text, Autor und Bilder aus der öffentlichen Ansicht (mit Cache) |
| `li_media` | Bilder → `<Vault>/Assets/linkedin` |
| `li_store` | SQLite-Status `new → fetched → written` |
| `li_obsidian` | Post-, Autoren- und Themennotizen, Dashboard, Ontologie |
| `li_mcp` | MCP-Server: `li_list_saved`, `li_get_post`, `li_download_media` |
| `apps/cli` | `li_insights`: `run` · `prepare` · `analyze` · `publish` · `status` · `demo` |

Jedes Paket ist einzeln lauffähig (`python -m <paket>`) und hat eigene Tests: `python -X utf8 -m pytest packages -q`
</details>

<details>
<summary><b>Datenschutz & Hinweise</b></summary>

- Liest nur die gespeicherten Posts **deines** Kontos.
- Gespeicherte Posts sind Inhalte Dritter (personenbezogen, urheberrechtlich geschützt). `data/` und der Vault sind gitignored. **Veröffentliche deinen Vault nicht.**
- `.env` mit dem Token ist gitignored.
- Die Inhalte kommen aus der öffentlichen Ansicht, mit Pausen und Limits und ohne Login. Das kann trotzdem die [LinkedIn-Nutzungsbedingungen](https://www.linkedin.com/legal/user-agreement) berühren. Nutzung nur privat und auf eigene Verantwortung.
- Steht in keiner Verbindung zu LinkedIn, Microsoft oder Anthropic.
</details>

## Lizenz

[MIT](LICENSE)
