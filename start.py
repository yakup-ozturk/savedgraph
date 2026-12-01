"""LinkedIn → Obsidian: one command for everything. Defaults live in config/settings.yaml.

  python start.py                                 everything with the values from config/settings.yaml
  python start.py --range 1m --rounds 3           last month, 3 rounds (up to 30 posts)
  python start.py --rounds all                    until the whole time range is done (Ctrl+C aborts)
  python start.py --range 2026-08-01..2026-09-30  fixed time range
  python start.py --source urls                   links from data/manual_urls.txt
  python start.py --source demo                   dummy data in demo/LinkedinDemo (no LinkedIn, no Claude)
  python start.py --status                        only show progress
  python start.py --check                         is the LinkedIn API ready (token valid, data processed)?

Each round: fetch list → load content + images → Claude analyzes → notes in Obsidian.
Finished posts are skipped; every round goes further into the past.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PYTHON = next((p for p in (ROOT / ".venv" / "Scripts" / "python.exe", ROOT / ".venv" / "bin" / "python") if p.exists()),
                   Path(sys.executable))


def load_settings() -> dict:
    """Simple key: value lines from config/settings.yaml (without PyYAML, so start.py runs with any Python)."""
    path = ROOT / "config" / "settings.yaml"
    settings = {}
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        key, sep, value = line.split("#", 1)[0].partition(":")
        if sep and value.strip():
            settings[key.strip()] = value.strip()
    return settings


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console: arrows in --help
    s = load_settings()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", choices=["linkedin", "urls", "demo"], default=s.get("default_source", "linkedin"),
                    help="linkedin = API, urls = data/manual_urls.txt, demo = dummy data (default: %(default)s)")
    ap.add_argument("--range", default=s.get("default_range", "3m"),
                    help="e.g. 1m, 3m, 6m, 1y, 90d or 2026-08-01..2026-09-30 (default: %(default)s)")
    ap.add_argument("--limit", type=int, default=int(s.get("limit_per_run", 10)), help="posts per round (default: %(default)s)")
    ap.add_argument("--rounds", default=s.get("default_rounds", "1"),
                    help="rounds in a row, or 'all' = until the time range is complete (default: %(default)s)")
    ap.add_argument("--status", action="store_true", help="only show progress, process nothing")
    ap.add_argument("--check", action="store_true", help="check whether the LinkedIn API is ready")
    args = ap.parse_args()

    if args.check:
        cmd = ["check"]
    elif args.source == "demo":
        cmd = ["demo", "--vault", str(ROOT / "demo" / "LinkedinDemo")]
    else:
        source = "dma" if args.source == "linkedin" else "manual"
        time_range = args.range if args.source == "linkedin" else "2000-01-01.."
        common = ["--source", source, "--range", time_range]
        batches = "0" if str(args.rounds).lower() == "all" else str(int(args.rounds))
        cmd = ["status", *common] if args.status else ["run", *common, "--limit", str(args.limit), "--batches", batches]

    env = {**os.environ, "PYTHONUTF8": "1"}
    sys.exit(subprocess.call([str(VENV_PYTHON), "-X", "utf8", "-m", "li_insights", *cmd], cwd=ROOT, env=env))


if __name__ == "__main__":
    main()
