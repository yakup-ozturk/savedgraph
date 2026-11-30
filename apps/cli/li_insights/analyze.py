"""Analyse ohne Chat: startet Claude Code headless (`claude -p`) mit dem Skill post-analysis.

Läuft über das Claude-Code-Abo (kein API-Key). Claude darf nur lesen, im Web suchen und JSON-Dateien schreiben.
"""
import json
import logging
import shutil
import subprocess
from pathlib import Path

from li_core import config

log = logging.getLogger("li-insights")

ALLOWED_TOOLS = ["Read", "Write", "Glob", "Grep", "WebSearch", "WebFetch", "Skill"]

PROMPT = """Analysiere die folgenden gespeicherten LinkedIn-Posts strikt nach dem Skill post-analysis \
(inkl. tech-currency-check). Keine Rückfragen, keine anderen Dateien ändern.

Für jede activity_id:
- Post lesen: data/posts/<activity_id>.json
- Bilder ansehen: {vault}/<local_images-Eintrag>
- Ergebnis schreiben: data/analysis/<activity_id>.json (Schema aus dem Skill)

activity_ids:
{ids}

Gib am Ende pro Post genau eine Zeile aus: <activity_id> | <titel> | <themen> | <status>"""


def analyze(ids: list[str], analysis_dir: Path, vault: Path, model: str | None = None, timeout_min: int = 30) -> list[str]:
    """Analysiert die Posts in einer Claude-Session. Gibt die IDs zurück, für die danach gültiges JSON existiert."""
    if not ids:
        log.info("Nichts zu analysieren")
        return []
    claude = shutil.which("claude")
    if not claude:
        raise SystemExit("Claude-Code-CLI nicht gefunden (npm install -g @anthropic-ai/claude-code)")
    analysis_dir.mkdir(parents=True, exist_ok=True)
    cmd = [claude, "-p", "--permission-mode", "acceptEdits", "--add-dir", str(vault),
           "--allowedTools", *ALLOWED_TOOLS]
    if model:
        cmd += ["--model", model]
    log.info("Claude analysiert %d Posts (kann einige Minuten dauern) …", len(ids))
    prompt = PROMPT.format(vault=vault.as_posix(), ids="\n".join(ids))
    # Prompt über stdin: robust gegen Zeilenumbrüche/Sonderzeichen im Windows-.cmd-Shim
    result = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", cwd=config.ROOT, timeout=timeout_min * 60)
    if result.returncode:
        log.warning("Claude beendete mit Code %s", result.returncode)

    done = []
    for i in ids:
        path = analysis_dir / f"{i}.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("activity_id") == i and data.get("title") and data.get("summary"):
                done.append(i)
                continue
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        log.warning("Keine gültige Analyse für %s", i)
    return done
