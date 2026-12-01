"""python -m li_obsidian init                    – create vault folders + dashboard
python -m li_obsidian write <analysis.json>   – write the note for one analysis (post must be cached in data/posts/)
python -m li_obsidian refresh                 – rebuild topic pages (e.g. after editing topics.yaml)
"""
import argparse
import json
from pathlib import Path

from li_content import load_cached
from li_core import Analysis, config, from_dict
from li_obsidian import TopicIndex, init_vault, write_post
from li_obsidian.topic_pages import refresh_topics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init", "write", "refresh"])
    ap.add_argument("analysis", nargs="?", type=Path)
    ap.add_argument("--vault", type=Path, default=None)
    args = ap.parse_args()
    vault = args.vault or config.vault_dir()

    if args.cmd == "refresh":
        print("\n".join(refresh_topics(vault, TopicIndex.load())))
    elif args.cmd == "init":
        init_vault(vault)
        print(f"Vault prepared: {vault}")
    else:
        analysis = from_dict(Analysis, json.loads(args.analysis.read_text(encoding="utf-8")))
        post = load_cached(analysis.activity_id)
        if not post:
            raise SystemExit(f"Post {analysis.activity_id} not in data/posts/ – run the pipeline step 'prepare' first")
        print(write_post(vault, post, analysis))


if __name__ == "__main__":
    main()
