<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="savedgraph" width="440">
  </picture>
</p>

<h3 align="center">Turn your saved LinkedIn posts into a personal knowledge graph</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/Obsidian-Knowledge%20Graph-7C3AED?logo=obsidian&logoColor=white" alt="Obsidian">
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
    <td align="center"><b>LinkedIn</b><br><sub>your saved posts</sub></td>
    <td></td>
    <td align="center"><b>AI</b><br><sub>reads, summarizes, rates</sub></td>
    <td></td>
    <td align="center"><b>Obsidian</b><br><sub>your connected knowledge</sub></td>
  </tr>
</table>

<br>

## Problem

Posts you "save" on LinkedIn are hard to find again: there is **no search**, **no folders** and **no export**. And after a few months, some of them are **already outdated**.

## Solution

`savedgraph` collects all your saved posts automatically. An AI reads each post, summarizes it and assigns it to topics. The result lands in Obsidian as linked notes.

## Benefits

| | |
|---|---|
| 🔎 **Find again** | full-text search across all saved posts |
| 🧭 **Overview** | posts organized by topic, author and time |
| ⏱️ **Save time** | key message and learnings at a glance |
| 🚦 **Stay current** | traffic light 🟢 🟡 🔴 shows whether an approach is still state of the art |

<p align="center"><img src="assets/knowledge-graph.svg" alt="Knowledge graph in Obsidian" width="85%"></p>

## Getting started

<img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="22" align="left" alt="Python">&nbsp;**Install once**

```bash
git clone https://github.com/yakup-ozturk/savedgraph.git
cd savedgraph
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt    # macOS/Linux: .venv/bin/python -m pip …
```

`start.py` automatically uses this `.venv` – no need to activate it.

▶️ **Try it with sample data** (no LinkedIn, no AI needed)

```bash
python start.py --source demo
```

🚀 **With your own LinkedIn posts**: add your LinkedIn access to `.env` once ([guide](docs/linkedin-api.md)), then:

```bash
python start.py
```

Then open `demo/LinkedinDemo` or your own vault in Obsidian. Done.

### Choosing what to process

```bash
python start.py --range 10d      # posts you saved in the last 10 days
python start.py --range 3m       # … in the last 3 months (default)
python start.py --status         # only show what is done and what is still open
```

Ranges: `10d` days · `2w` weeks · `3m` months · `1y` years · `2026-11-01..2026-11-30` fixed dates.

**Why it runs in rounds:** posts are processed in rounds of 10 until the whole range is done. After every round the notes are already in Obsidian – so you can stop at any time (Ctrl+C) and the next start continues where it left off. Posts that are already done are never processed (or paid for) twice. To limit a run, add e.g. `--rounds 2` (= at most 20 posts).

## What you need

| | | |
|:-:|---|---|
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="28"> | **Python 3.11+** | to run it |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linkedin/linkedin-original.svg" width="28"> | **LinkedIn account in the EU/EEA/CH** + API access | [guide](docs/linkedin-api.md) |
| <img src="https://cdn.simpleicons.org/claude/D97757" width="28"> | **Claude Code** with a Claude subscription | for the AI analysis |
| <img src="https://cdn.simpleicons.org/obsidian/7C3AED" width="28"> | **Obsidian** (free) | [setup](docs/obsidian.md) |

## Documentation

| Guide | Contents |
|---|---|
| [LinkedIn API & data access](docs/linkedin-api.md) | enabling the API, access token, how on-behalf-of access works |
| [Setting up Obsidian](docs/obsidian.md) | vault setup, Dataview, note structure, topic ontology |
| [Technical details](docs/technical.md) | all commands, configuration, architecture, privacy |

## Disclaimer

savedgraph is an independent, personal open-source project. It is not affiliated with, endorsed or sponsored by LinkedIn, Microsoft, Anthropic or Obsidian.
It only reads the saved posts of your own account. Saved posts are third-party content – keep your vault private and use the tool in line with the [LinkedIn User Agreement](https://www.linkedin.com/legal/user-agreement), at your own risk.

<sub>LinkedIn is a trademark of LinkedIn Corporation. Claude is a trademark of Anthropic, PBC. Obsidian is a trademark of Dynalist Inc. Python is a registered trademark of the Python Software Foundation. All trademarks are used for identification purposes only.</sub>

## License

Released under the [MIT License](LICENSE) · © 2026 Yakup Öztürk
