"""Analysis without a chat: runs Claude Code headless (`claude -p`) with the post-analysis skill.

Uses the Claude Code subscription (no API key). Claude may only read, search the web and write JSON files.
"""
import json
import logging
import shutil
import subprocess
from pathlib import Path

from li_core import config

log = logging.getLogger("li-insights")

ALLOWED_TOOLS = ["Read", "Write", "Glob", "Grep", "WebSearch", "WebFetch", "Skill"]

PROMPT = """Analyze the following saved LinkedIn posts strictly following the post-analysis skill \
(including tech-currency-check). No questions, do not modify any other files.
Write all texts in {language}.

For each activity_id:
- Read the post: data/posts/<activity_id>.json
- Look at the images: {vault}/<local_images entry>
- Write the result: data/analysis/<activity_id>.json (schema from the skill)

activity_ids:
{ids}

At the end print exactly one line per post: <activity_id> | <title> | <topics> | <status>"""


def analyze(ids: list[str], analysis_dir: Path, vault: Path, model: str | None = None, timeout_min: int = 30) -> list[str]:
    """Analyzes the posts in one Claude session. Returns the IDs for which valid JSON exists afterwards."""
    if not ids:
        log.info("Nothing to analyze")
        return []
    claude = shutil.which("claude")
    if not claude:
        raise SystemExit("Claude Code CLI not found (npm install -g @anthropic-ai/claude-code)")
    analysis_dir.mkdir(parents=True, exist_ok=True)
    cmd = [claude, "-p", "--permission-mode", "acceptEdits", "--add-dir", str(vault),
           "--allowedTools", *ALLOWED_TOOLS]
    if model:
        cmd += ["--model", model]
    log.info("Claude is analyzing %d posts (this can take a few minutes) …", len(ids))
    language = config.settings().get("analysis_language", "English")
    prompt = PROMPT.format(vault=vault.as_posix(), ids="\n".join(ids), language=language)
    # Prompt via stdin: robust against line breaks/special characters in the Windows .cmd shim
    result = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", cwd=config.ROOT, timeout=timeout_min * 60)
    if result.returncode:
        log.warning("Claude exited with code %s", result.returncode)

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
        log.warning("No valid analysis for %s", i)
    return done
