"""python -m li_obsidian init                    – Vault-Ordner + Dashboard anlegen
python -m li_obsidian write <analysis.json>   – Notiz zu einer Analyse schreiben (Post muss in data/posts/ gecacht sein)
python -m li_obsidian demo --vault <dir>      – Dummy-Notizen in einen (Test-)Vault schreiben
python -m li_obsidian refresh                 – Themenseiten neu aufbauen (z. B. nach Änderung an topics.yaml)
"""
import argparse
import json
from importlib.resources import files
from pathlib import Path

from li_content import load_cached
from li_core import Analysis, Post, config, from_dict
from li_obsidian import TopicIndex, init_vault, write_post
from li_obsidian.topic_pages import refresh_topics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init", "write", "demo", "refresh"])
    ap.add_argument("analysis", nargs="?", type=Path)
    ap.add_argument("--vault", type=Path, default=None)
    args = ap.parse_args()
    vault = args.vault or config.vault_dir()

    if args.cmd == "refresh":
        print("\n".join(refresh_topics(vault, TopicIndex.load())))
    elif args.cmd == "init":
        init_vault(vault)
        print(f"Vault vorbereitet: {vault}")
    elif args.cmd == "write":
        analysis = from_dict(Analysis, json.loads(args.analysis.read_text(encoding="utf-8")))
        post = load_cached(analysis.activity_id)
        if not post:
            raise SystemExit(f"Post {analysis.activity_id} nicht in data/posts/ – erst Pipeline 'prepare' laufen lassen")
        print(write_post(vault, post, analysis))
    else:
        raw = json.loads(files("li_obsidian").joinpath("fixtures/dummy_analyses.json").read_text(encoding="utf-8"))
        for data in raw:
            analysis = from_dict(Analysis, data)
            post = Post(activity_id=analysis.activity_id, url="https://www.linkedin.com/", author="Dummy Autor",
                        text=analysis.summary, posted_at="2026-10-01", saved_at="2026-10-02")
            print(write_post(vault, post, analysis))


if __name__ == "__main__":
    main()
