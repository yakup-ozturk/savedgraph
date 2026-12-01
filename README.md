<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="savedgraph" width="440">
  </picture>
</p>

<h3 align="center">Aus gespeicherten LinkedIn-Posts wird ein persönliches Wissensnetz</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/Obsidian-Wissensgraph-7C3AED?logo=obsidian&logoColor=white" alt="Obsidian">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="MIT"></a>
</p>

<br>

<table align="center">
  <tr>
    <td align="center" width="170"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linkedin/linkedin-original.svg" width="64" alt="LinkedIn"></td>
    <td align="center">➜</td>
    <td align="center" width="170"><img src="https://cdn.simpleicons.org/claude/D97757" width="64" alt="Claude"></td>
    <td align="center">➜</td>
    <td align="center" width="170"><img src="https://cdn.simpleicons.org/obsidian/7C3AED" width="64" alt="Obsidian"></td>
  </tr>
  <tr>
    <td align="center"><b>LinkedIn</b><br><sub>deine gespeicherten Posts</sub></td>
    <td></td>
    <td align="center"><b>KI</b><br><sub>liest, fasst zusammen, bewertet</sub></td>
    <td></td>
    <td align="center"><b>Obsidian</b><br><sub>dein vernetztes Wissen</sub></td>
  </tr>
</table>

<br>

## Problem

Wer auf LinkedIn Beiträge „speichert“, findet sie kaum wieder: Es gibt **keine Suche**, **keine Ordner** und **keinen Export**. Dazu ist manches nach Monaten **schon veraltet**.

## Lösung

`savedgraph` holt alle gespeicherten Posts automatisch ab. Eine KI liest jeden Post, fasst ihn zusammen und ordnet ihn Themen zu. Das Ergebnis landet als vernetzte Notizen in Obsidian.

## Nutzen

| | |
|---|---|
| 🔎 **Wiederfinden** | Volltextsuche über alle gespeicherten Posts |
| 🧭 **Überblick** | Posts sind nach Themen, Autoren und Zeit geordnet |
| ⏱️ **Zeit sparen** | Kernaussage und Learnings stehen auf einen Blick |
| 🚦 **Aktuell bleiben** | Ampel 🟢 🟡 🔴 zeigt, ob ein Ansatz noch Stand der Technik ist |

<p align="center"><img src="assets/knowledge-graph.svg" alt="Wissensnetz in Obsidian" width="85%"></p>

## So startest du es

<img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="22" align="left" alt="Python">&nbsp;**Einmalig installieren**

```bash
git clone https://github.com/<dein-account>/savedgraph.git
cd savedgraph
pip install -r requirements.txt
```

▶️ **Ausprobieren mit Beispieldaten** (ohne LinkedIn, ohne KI)

```bash
python start.py --quelle demo
```

🚀 **Mit deinen eigenen LinkedIn-Posts**: einmalig den LinkedIn-Zugang in `.env` eintragen ([Anleitung](docs/linkedin-api.md)), dann:

```bash
python start.py
```

Den Ordner `demo/LinkedinDemo` bzw. deinen Vault dann in Obsidian öffnen. Fertig.

## Was du brauchst

| | | |
|:-:|---|---|
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="28"> | **Python 3.11+** | zum Starten |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linkedin/linkedin-original.svg" width="28"> | **LinkedIn-Konto in EU/EWR/CH** + API-Freischaltung | [Anleitung](docs/linkedin-api.md) |
| <img src="https://cdn.simpleicons.org/claude/D97757" width="28"> | **Claude Code** mit Claude-Abo | für die KI-Analyse |
| <img src="https://cdn.simpleicons.org/obsidian/7C3AED" width="28"> | **Obsidian** (kostenlos) | [Einrichtung](docs/obsidian.md) |

## Mehr Details

📘 [LinkedIn-API & Datenzugriff](docs/linkedin-api.md) · 🗂️ [Obsidian einrichten](docs/obsidian.md) · ⚙️ [Technik, Befehle & Datenschutz](docs/technik.md)

<sub>Privates Open-Source-Projekt · steht in keiner Verbindung zu LinkedIn, Anthropic oder Obsidian · [MIT-Lizenz](LICENSE)</sub>
