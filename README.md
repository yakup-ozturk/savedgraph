# savedgraph

**Gespeicherte LinkedIn-Posts → KI-Analyse → vernetzter Wissensgraph in Obsidian.**

`savedgraph` holt die Posts, die du auf LinkedIn mit „Speichern“ markiert hast, über die offizielle LinkedIn-Datenportabilitäts-API (DMA), lässt sie von Claude Code zusammenfassen, verschlagworten und auf Aktualität prüfen und schreibt sie als verlinkte Notizen in einen Obsidian-Vault. Daraus entsteht ein durchsuchbarer Wissensgraph aus Posts, Autoren und Themen.

```
LinkedIn „Gespeichert“  ──►  DMA-API (URL + Datum)  ──►  öffentliche Post-Ansicht (Text, Autor, Bilder)
                                                                   │
                     Obsidian-Vault  ◄──  li_obsidian  ◄──  Claude Code (Analyse + Aktualitätscheck)
              (Posts · Autoren · Themen · Dashboard)
```

---

## Inhalt

- [Warum dieses Projekt?](#warum-dieses-projekt)
- [Was am Ende herauskommt](#was-am-ende-herauskommt)
- [Voraussetzungen](#voraussetzungen)
- [LinkedIn-API freischalten (Schritt für Schritt)](#linkedin-api-freischalten-schritt-für-schritt)
- [Wie der Zugriff „on behalf of“ funktioniert](#wie-der-zugriff-on-behalf-of-funktioniert)
- [Installation](#installation)
- [Nutzung](#nutzung)
- [Architektur](#architektur)
- [Themen-Ontologie](#themen-ontologie)
- [Datenschutz und rechtliche Hinweise](#datenschutz-und-rechtliche-hinweise)
- [Bekannte Einschränkungen](#bekannte-einschränkungen)

---

## Warum dieses Projekt?

Auf LinkedIn speichert man schnell einen Post („Später lesen“), findet ihn aber kaum wieder:

- **Keine Suche, keine Tags, keine Ordner.** Die Liste „Meine Elemente → Gespeicherte Beiträge“ ist eine endlose, unsortierte Timeline.
- **Kein Export.** LinkedIn bietet in der Oberfläche keine Möglichkeit, gespeicherte Posts strukturiert herunterzuladen.
- **Kein Zusammenhang.** Zehn Posts zu RAG, MCP oder KI-Agenten von zehn Autoren stehen unverbunden nebeneinander.
- **Wissen veraltet.** Ein Tutorial von vor einem Jahr kann heute überholt sein (Beispiel: LangChain `AgentExecutor` → LangGraph), ohne dass man es merkt.

`savedgraph` macht aus dieser Liste eine eigene Wissensbasis:

| Problem | Lösung |
|---|---|
| nicht durchsuchbar | jede gespeicherte Post wird eine Markdown-Notiz mit Volltext |
| keine Struktur | Themen aus einer kontrollierten Ontologie (`config/topics.yaml`) mit Ober-/Unterthemen und Synonymen |
| keine Verbindungen | Wiki-Links zwischen Posts, Autoren und Themen → Obsidian-Graph-Ansicht |
| keine Einordnung | Claude fasst zusammen, beschreibt Bilder, leitet Learnings ab |
| veraltetes Wissen | Aktualitätscheck mit Websuche: `aktuell` / `teilweise-veraltet` / `veraltet` + Nachfolger + Quellen |

---

## Was am Ende herauskommt

```
<Vault>/
├── Posts/2026/2026-11-02 – Anna Beispiel – Agentic RAG als neues Standardmuster.md
├── Autoren/Anna Beispiel.md          # Dataview-Liste aller Posts dieser Person
├── Themen/RAG.md                     # Ober-/Unterthemen, Synonyme, alle Posts mit Kernaussage
├── Assets/linkedin/<id>_1.png        # Bilder der Posts
└── _Dashboards/Übersicht.md          # neueste Posts, veraltete Posts, Posts je Thema, offene Learnings
```

Eine Post-Notiz (gekürzt):

```markdown
---
urn: "urn:li:activity:7499027998310400003"
autor: "[[David Test]]"
gepostet: "2026-08-28"
gespeichert: "2026-09-01"
themen: ["[[KI-Agenten]]", "[[LangChain]]"]
status: "veraltet"
nachfolger: "LangGraph"
tags: ["linkedin", "ki-agenten", "künstliche-intelligenz", "langchain", "status/veraltet"]
---
# LangChain AgentExecutor Tutorial
## Zusammenfassung …
## Was das Bild zeigt …
## Kernaussage …
## Was ich daraus lernen sollte
- [ ] ReAct-Grundprinzip verstehen
## Aktualität: 🔴 veraltet
**Neuerer Ansatz:** LangGraph
## Originaltext …
## Meine Notizen        ← bleibt bei jedem erneuten Lauf erhalten
```

Ausprobieren ohne LinkedIn-Zugang und ohne Claude: `python start.py --quelle demo` erzeugt einen Beispiel-Vault in `demo/LinkedinDemo`.

---

## Voraussetzungen

| Was | Wofür | Pflicht? |
|---|---|---|
| **LinkedIn-Konto mit Standort EU/EWR oder Schweiz** | Die Member Data Portability API existiert wegen des EU Digital Markets Act (DMA) und steht nur Mitgliedern aus diesen Regionen zur Verfügung. | für `--quelle linkedin` |
| **LinkedIn-Developer-App** mit dem Produkt *Member Data Portability API (Member)* und einem Access Token | Liefert die Liste gespeicherter Posts ([Anleitung unten](#linkedin-api-freischalten-schritt-für-schritt)). | für `--quelle linkedin` |
| **Python ≥ 3.11** und **Git** | Pipeline, Pakete, Tests. Externe Python-Pakete werden über `requirements.txt` installiert: nur `pyyaml`, `mcp` und `pytest`. | ja |
| **[Node.js](https://nodejs.org) ≥ 18** | Wird nur für die Installation von Claude Code gebraucht. | ja |
| **[Claude Code](https://docs.claude.com/en/docs/claude-code) CLI** mit Claude-Abo (Pro/Max) oder Anthropic-Konto | Analysiert die Posts. Läuft headless über `claude -p`. Installation: `npm install -g @anthropic-ai/claude-code`, danach einmal `claude` starten und einloggen. | ja (außer im Demo-Modus) |
| **[Obsidian](https://obsidian.md)** (kostenlos, Windows/macOS/Linux) | Zum Lesen und Navigieren des erzeugten Wissensgraphen: Notizen, Links, Graph-Ansicht ([Einrichtung unten](#obsidian-einrichten)). | empfohlen |
| Obsidian-Community-Plugin **[Dataview](https://github.com/blacksmithgu/obsidian-dataview)** | Ohne Dataview bleiben Dashboard und Autorenseiten leer, weil sie aus Dataview-Abfragen bestehen. Die Post- und Themennotizen funktionieren auch ohne. | empfohlen |

Die Notizen sind normale Markdown-Dateien. Obsidian ist zum Ansehen gedacht, die Pipeline selbst braucht es nicht.

Ohne API-Zugang funktioniert das Projekt trotzdem: Mit `--quelle urls` liest es Post-Links aus `data/manual_urls.txt`, und `--quelle demo` läuft komplett ohne LinkedIn und ohne Claude.

---

## LinkedIn-API freischalten (Schritt für Schritt)

Die normalen LinkedIn-APIs (z. B. „Sign In with LinkedIn“) geben gespeicherte Posts **nicht** heraus. Der einzige offizielle Weg ist die **Member Data Portability API**, die LinkedIn zur Erfüllung des DMA anbietet. Für den Eigengebrauch ist sie *self-serve*, also ohne Prüfung durch LinkedIn freischaltbar.

1. **App anlegen** im [LinkedIn Developer Portal](https://www.linkedin.com/developers/apps) → *Create app*.
   - Als LinkedIn-Page **die Standardseite „Member Data Portability (Member) Default Company“** auswählen. Nur mit dieser Seite lässt sich das Produkt später anfordern; eine eigene Unternehmensseite ist nicht nötig.
2. **Produkt anfordern:** In der App unter *Products* → **Member Data Portability API (Member)** → *Request access* und die Nutzungsbedingungen akzeptieren. Der Zugriff wird danach sofort gewährt.
3. **Access Token erzeugen** mit dem [OAuth Token Generator](https://www.linkedin.com/developers/tools/oauth/token-generator):
   - App auswählen, Scope **`r_dma_portability_self_serve`** anhaken, mit dem eigenen LinkedIn-Konto zustimmen.
   - Den Token in `.env` als `LI_ACCESS_TOKEN` eintragen (Vorlage: `.env.example`). Member-Tokens laufen nach einiger Zeit ab (bei LinkedIn typischerweise 60 Tage) und müssen dann neu erzeugt werden.
4. **Warten, bis LinkedIn die Daten aufbereitet hat.** Nach der ersten Zustimmung bereitet LinkedIn die historischen Daten auf. Bis dahin antwortet die API mit `404 No data found`. Den Stand prüft:
   ```bash
   python -X utf8 scripts/probe_dma.py          # zeigt, welche Domains schon bereitstehen
   ```
   Sobald `ACTOR_SAVE_ITEM ✅ bereit` erscheint, kann es losgehen.

**Erprobte technische Details:**

| Detail | Wert |
|---|---|
| Endpoint | `GET https://api.linkedin.com/rest/memberSnapshotData?q=criteria&domain=ACTOR_SAVE_ITEM&start=<n>` |
| Pflicht-Header | `Authorization: Bearer <token>`, `LinkedIn-Version: 202312` (andere Versionen liefern `426`) |
| Inhalt je Zeile | `{"savedItem": "<Post-URL>", "CreatedTime": "2026-11-15 14:01:54"}` – **nur URL und Speicherdatum** |
| Paging | `start` = Seitenindex; `404 No data found` = Seitenende |
| Changelog | `memberChangeLogs` hält Ereignisse nur **28 Tage** → `scripts/fetch_changelog.py` mindestens wöchentlich laufen lassen, wenn man ihn nutzen will |

Offizielle Dokumentation: [Member Data Portability (Member)](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/member-data-portability-member) · [Member Snapshot API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/shared/member-snapshot-api) · [Member Changelog API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/shared/member-changelog-api)

> Die Scope-Bezeichnung ist in LinkedIns Dokumentation nicht einheitlich (`r_dma_portability_self_serve` vs. `r_dma_portability_member`). Maßgeblich ist, was der Token Generator für deine App anbietet.

---

## Wie der Zugriff „on behalf of“ funktioniert

Die API arbeitet nach dem **On-Behalf-Of-Prinzip (OBO)** von OAuth 2.0: Die App hat keine eigenen Rechte auf LinkedIn-Daten. Sie handelt ausschließlich **im Auftrag eines Mitglieds**, das ausdrücklich zugestimmt hat, und sieht nur dessen Daten.

```
 Du (Mitglied)                LinkedIn (Authorization Server)            savedgraph (deine App)
      │  1. Token Generator: App + Scope wählen  │                                 │
      │ ───────────────────────────────────────► │                                 │
      │  2. Einwilligung (Consent-Dialog)         │                                 │
      │ ───────────────────────────────────────► │                                 │
      │                                          │  3. Access Token                │
      │ ◄─────────────────────────────────────── │   (gebunden an Mitglied + App)  │
      │  4. Token in .env                                                          │
      │ ─────────────────────────────────────────────────────────────────────────► │
      │                                          │  5. API-Aufruf mit Bearer-Token │
      │                                          │ ◄────────────────────────────── │
      │                                          │  6. NUR die Daten dieses        │
      │                                          │     Mitglieds                   │
      │                                          │ ──────────────────────────────► │
```

Was das konkret heißt:

- **Der Token ist der Auftrag.** Er verbindet *ein* Mitglied mit *einer* App und *einem* Scope. Wer den Token besitzt, liest die Daten dieses Mitglieds. Deshalb gehört er in `.env` (gitignored) und nie in Code oder Logs.
- **Self-Serve (Member) vs. 3rd Party:** Im Self-Serve-Modus bist du Entwickler und Mitglied zugleich, also autorisierst du deine eigene App für dein eigenes Konto. Eine App, die das für *fremde* Mitglieder tun soll, braucht das Produkt *Member Data Portability API (3rd Party)*, und das setzt ein Review durch LinkedIn voraus. `savedgraph` ist bewusst für den Self-Serve-Fall gebaut.
- **Widerruf:** Die Einwilligung lässt sich jederzeit in den LinkedIn-Einstellungen unter den berechtigten Apps zurückziehen. Danach ist der Token wertlos.
- **Nur Lesen:** Der Scope erlaubt ausschließlich das Lesen der eigenen Daten. Es wird nichts auf LinkedIn gepostet, geliked oder verändert.

### Warum zusätzlich die öffentliche Post-Ansicht?

Die DMA-API liefert für gespeicherte Posts **nur die URL und das Speicherdatum**, keinen Text, keinen Autor und keine Bilder. Für den Inhalt ruft `li_content` deshalb die **öffentliche, nicht eingeloggte Ansicht** des Posts ab (zuerst die Original-URL, dann die Embed-Ansicht) und liest die strukturierten Metadaten (`JSON-LD`, `og:`-Tags):

- kein Login, keine Cookies, kein Session-Scraping,
- 5–10 Sekunden Pause zwischen Abrufen, standardmäßig höchstens 10 neue Posts pro Runde,
- Posts, die nicht öffentlich sind (nur für Kontakte sichtbar, gelöscht), werden als `failed` markiert und nicht weiter versucht.

Das Veröffentlichungsdatum wird ohne Netzwerkzugriff aus der Activity-ID berechnet (die oberen 41 Bit einer LinkedIn-ID sind ein Millisekunden-Zeitstempel).

---

## Installation

```bash
git clone https://github.com/<dein-account>/savedgraph.git
cd savedgraph

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env                   # LI_ACCESS_TOKEN und VAULT_PATH eintragen
cp config/profile.example.md config/profile.md   # optional: eigener Kontext für die Learnings
```

Test der Installation:

```bash
python -X utf8 -m pytest packages -q
python start.py --quelle demo          # Beispiel-Vault in demo/LinkedinDemo
```

### Obsidian einrichten

1. [Obsidian](https://obsidian.md/download) installieren.
2. **Vault-Ordner festlegen:** einen vorhandenen Vault verwenden oder einen neuen, leeren Ordner anlegen. Den absoluten Pfad als `VAULT_PATH` in `.env` eintragen. Ohne diese Angabe wird `./vault` im Projektordner verwendet. Die Ordnerstruktur (`Posts/`, `Autoren/`, `Themen/`, `Assets/`, `_Dashboards/`) legt `savedgraph` beim ersten Lauf selbst an.
3. In Obsidian **„Ordner als Vault öffnen“** wählen und diesen Ordner öffnen. Zum Ausprobieren eignet sich auch der Demo-Vault `demo/LinkedinDemo`.
4. **Dataview installieren:** *Einstellungen → Community-Plugins → Eingeschränkten Modus deaktivieren → Durchsuchen → „Dataview“ → Installieren → Aktivieren.*
5. `_Dashboards/Übersicht.md` öffnen. Dort stehen die neuesten Posts, veraltete Posts, Posts je Thema und offene Learnings.
6. Optional: In der **Graph-Ansicht** (`Strg/Cmd + G`) nach `tag:#linkedin` filtern und nach Tags einfärben, z. B. `#status/veraltet` rot. So siehst du den Wissensgraphen aus Posts, Autoren und Themen.

Tipp: Bilder werden nach `Assets/linkedin/` geladen und eingebettet (`![[…]]`). Unter *Einstellungen → Dateien & Links* ist keine Anpassung nötig.

---

## Nutzung

Ein Befehl für alles. Die Standardwerte stehen in `config/settings.yaml`:

```bash
python start.py                                   # Werte aus settings.yaml (Standard: letzte 3 Monate)
python start.py --zeitraum 1m --runden 3          # letzter Monat, 3 Runden à 10 Posts
python start.py --runden alle                     # bis der Zeitraum komplett ist (Strg+C bricht ab)
python start.py --zeitraum 2026-08-01..2026-09-30 # fester Zeitraum
python start.py --quelle urls                     # Links aus data/manual_urls.txt statt API
python start.py --status                          # nur Fortschritt anzeigen
```

Jede Runde läuft so ab: **Liste holen → Inhalte und Bilder laden → Claude analysiert → Notizen schreiben.** Bereits fertige Posts werden übersprungen, und jede Runde arbeitet sich weiter in die Vergangenheit vor. Der Fortschritt steht in `data/state.sqlite` (`new → fetched → written`, bzw. `failed`).

Die einzelnen Schritte lassen sich auch separat aufrufen:

```bash
python -X utf8 -m li_insights prepare --source dma --range 3m --limit 10
python -X utf8 -m li_insights analyze
python -X utf8 -m li_insights publish
python -X utf8 -m li_obsidian refresh     # Themenseiten/Tags nach Änderung an topics.yaml neu aufbauen
```

### Interaktiv mit Claude Code

Das Repo enthält Claude-Code-Skills (`.claude/skills/`) und einen MCP-Server (`.mcp.json`, startet mit dem `python` aus der aktivierten venv). In einer Claude-Code-Session im Projektordner genügt z. B.:

> „Synchronisiere meine gespeicherten LinkedIn-Posts der letzten 2 Monate.“
> „Welche meiner gespeicherten Posts zu RAG sind veraltet?“

| Skill | Aufgabe |
|---|---|
| `linkedin-sync` | orchestriert die Pipeline |
| `post-analysis` | Zusammenfassung, Bildbeschreibung, Kernaussage, Learnings, Themen → `data/analysis/<id>.json` |
| `tech-currency-check` | Aktualität per Websuche (max. 2 Suchen/Post, Quellenpflicht) |
| `obsidian-note` | Vault-Konventionen und Fragen an die eigene Sammlung |

MCP-Tools: `li_list_saved`, `li_get_post`, `li_download_media`.

---

## Architektur

Monorepo aus kleinen Paketen. Jedes ist einzeln lauffähig (`python -m <paket>`), hat eigene Tests und Dummy-Daten und hängt nur von `li_core` ab.

| Paket | Aufgabe |
|---|---|
| `li_core` | Datenmodelle (`SavedItem`, `Post`, `Analysis`), Activity-ID → Datum, Zeitraum-Parser, Konfiguration |
| `li_source` | Liste gespeicherter Posts: `dma` (API), `manual` (Textdatei), `dummy` |
| `li_content` | Autor, Text und Bilder je Post aus der öffentlichen Ansicht, mit Datei-Cache |
| `li_media` | Bilder nach `<Vault>/Assets/linkedin` |
| `li_store` | SQLite-Verarbeitungsstatus, verhindert Doppelverarbeitung |
| `li_obsidian` | Post-, Autoren- und Themennotizen, Dashboard, Ontologie |
| `li_mcp` | MCP-Server für Claude Code |
| `apps/cli` | `li_insights`-CLI, verbindet alle Pakete |

Designentscheidungen:

- **Idempotent:** Erneute Läufe überschreiben Post-Notizen, aber der Abschnitt *Meine Notizen* sowie eigene Ergänzungen auf Autoren- und Themenseiten (unterhalb von `li:auto:end`) bleiben erhalten.
- **Analyse über Claude Code statt eigener LLM-Integration:** Claude kann Bilder lesen, im Web suchen und schreibt strikt gegen ein JSON-Schema. Die Pipeline prüft danach, ob gültiges JSON existiert.
- **Keine schweren Abhängigkeiten:** HTTP über `urllib`, Persistenz über SQLite und JSON, nur `pyyaml` und `mcp` als externe Pakete.

---

## Themen-Ontologie

`config/topics.yaml` ist ein kontrolliertes Vokabular mit `name`, `parent` und `aliases`:

```yaml
- name: RAG
  parent: LLM
  aliases: [Retrieval Augmented Generation, Agentic RAG, GraphRAG]
```

- Synonyme werden automatisch auf den kanonischen Namen abgebildet.
- Post-Notizen erhalten Tags für ihre Themen **und alle Oberthemen** (`#rag`, `#llm`, `#künstliche-intelligenz`).
- Themen, die Claude neu vorschlägt, erscheinen mit `status: vorschlag` und werden erst nach deiner Bestätigung in die YAML übernommen.
- Die mitgelieferte Liste (KI, Agenten, Daten, Supply Chain …) ist ein Beispiel. Passe sie an deine Interessen an und führe danach `python -X utf8 -m li_obsidian refresh` aus.

---

## Datenschutz und rechtliche Hinweise

- **Nur eigene Daten:** Das Tool liest ausschließlich die gespeicherten Posts des Kontos, das den Token erzeugt hat.
- **Fremde Inhalte bleiben lokal:** Die gespeicherten Posts stammen von anderen Personen und enthalten personenbezogene Daten (Namen, Profil-URLs, Bilder) sowie urheberrechtlich geschützte Inhalte. `data/` und der Vault sind deshalb gitignored. **Veröffentliche deinen Vault nicht.**
- **Secrets:** `.env` ist gitignored. Den Access Token niemals committen oder in Issues und Logs posten.
- **LinkedIn-Nutzungsbedingungen:** Die Liste der gespeicherten Posts kommt über die offizielle API. Der Abruf von Post-Inhalten über die öffentliche Ansicht ist zurückhaltend umgesetzt (Pausen, Limits, kein Login), kann aber trotzdem den [LinkedIn User Agreement](https://www.linkedin.com/legal/user-agreement) berühren. Nutzung nur für den privaten, persönlichen Gebrauch und auf eigene Verantwortung.
- Dieses Projekt steht in keiner Verbindung zu LinkedIn oder Microsoft.

---

## Bekannte Einschränkungen

- Nur für Mitglieder in EU/EWR und der Schweiz (DMA).
- Posts, die nur für Kontakte sichtbar sind, lassen sich ohne Login nicht anreichern und landen als `failed` im Status.
- Pro Post wird die öffentliche Ansicht genau einmal abgerufen. Spätere Änderungen am Post werden nicht nachgeladen (Cache in `data/posts/`).
- Die API-Version ist auf `202312` festgelegt. Ändert LinkedIn das, muss `VERSION` in `packages/li_source/src/li_source/dma.py` angepasst werden.
- Sprache von Notizen, Ordnern und CLI ist Deutsch.

---

## Lizenz

[MIT](LICENSE)
