"""LinkedIn → Obsidian: ein Befehl für alles. Standardwerte stehen in config/settings.yaml.

  python start.py                                   alles mit den Werten aus config/settings.yaml
  python start.py --zeitraum 1m --runden 3          letzter Monat, 3 Runden (bis zu 30 Posts)
  python start.py --runden alle                     so lange, bis der ganze Zeitraum fertig ist (Strg+C bricht ab)
  python start.py --zeitraum 2026-08-01..2026-09-30 fester Zeitraum
  python start.py --quelle urls                     Links aus data/manual_urls.txt
  python start.py --quelle demo                     Dummy-Daten in demo/LinkedinDemo (ohne LinkedIn, ohne Claude)
  python start.py --status                          nur Fortschritt anzeigen

Ablauf je Runde: Liste holen → Inhalte + Bilder laden → Claude analysiert → Notizen in Obsidian.
Bereits fertige Posts werden übersprungen; jede Runde geht weiter in die Vergangenheit.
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
    """Einfache key: value-Zeilen aus config/settings.yaml (ohne PyYAML, damit start.py mit jedem Python läuft)."""
    path = ROOT / "config" / "settings.yaml"
    settings = {}
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        key, sep, value = line.split("#", 1)[0].partition(":")
        if sep and value.strip():
            settings[key.strip()] = value.strip()
    return settings


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows-Konsole: Umlaute und Pfeile in --help
    s = load_settings()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quelle", choices=["linkedin", "urls", "demo"], default=s.get("default_source", "linkedin"),
                    help="linkedin = API, urls = data/manual_urls.txt, demo = Dummy-Daten (Standard: %(default)s)")
    ap.add_argument("--zeitraum", default=s.get("default_range", "3m"),
                    help="z. B. 1m, 3m, 6m, 1y, 90d oder 2026-08-01..2026-09-30 (Standard: %(default)s)")
    ap.add_argument("--anzahl", type=int, default=int(s.get("limit_per_run", 10)), help="Posts pro Runde (Standard: %(default)s)")
    ap.add_argument("--runden", default=s.get("default_rounds", "1"),
                    help="Runden nacheinander oder 'alle' = bis der Zeitraum komplett ist (Standard: %(default)s)")
    ap.add_argument("--status", action="store_true", help="nur Fortschritt anzeigen, nichts verarbeiten")
    args = ap.parse_args()

    if args.quelle == "demo":
        cmd = ["demo", "--vault", str(ROOT / "demo" / "LinkedinDemo")]
    else:
        source = "dma" if args.quelle == "linkedin" else "manual"
        time_range = args.zeitraum if args.quelle == "linkedin" else "2000-01-01.."
        common = ["--source", source, "--range", time_range]
        batches = "0" if str(args.runden).lower() == "alle" else str(int(args.runden))
        cmd = ["status", *common] if args.status else ["run", *common, "--limit", str(args.anzahl), "--batches", batches]

    python = str(VENV_PYTHON)
    env = {**os.environ, "PYTHONUTF8": "1"}
    sys.exit(subprocess.call([python, "-X", "utf8", "-m", "li_insights", *cmd], cwd=ROOT, env=env))


if __name__ == "__main__":
    main()
