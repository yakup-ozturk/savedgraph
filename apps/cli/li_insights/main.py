"""li-insights – pipeline across all packages.

  li-insights run --source dma --range 3m       EVERYTHING at once: prepare -> analyze -> publish (10 posts each)
  li-insights run --range 3m --batches 3        the same 3 times in a row (30 posts)
  li-insights prepare --source dma --range 3m   fetch list -> enrich content -> download images (status: fetched)
  li-insights analyze                           let Claude Code (headless) analyze waiting posts
  li-insights publish                           write analyses from data/analysis/ as notes into the vault
  li-insights pending                           posts waiting for analysis
  li-insights status --range 3m                 progress within the time range
  li-insights demo --vault <dir>                complete run with dummy data + dummy analyses
  li-insights check                             is the LinkedIn API ready (token valid, data processed)?
"""
import argparse
import json
import logging
import os
import shutil
from importlib.resources import files
from pathlib import Path

from li_content import FETCHERS, enrich, load_cached
from li_content.service import save_cached
from li_core import Analysis, SavedItem, config, from_dict, parse_range, to_dict
from li_insights.analyze import analyze
from li_media import download_images
from li_obsidian import init_vault, write_post
from li_source import SOURCES, get_source
from li_source.dma import domain_status
from li_store import Store

log = logging.getLogger("li-insights")


def analysis_dir() -> Path:
    return config.data_dir() / "analysis"


def saved_in_range(source: str, time_range: str) -> list[SavedItem]:
    """Saved posts within the time range, newest first (so every run works its way further into the past)."""
    items = get_source(source).fetch_saved(parse_range(time_range))
    return sorted(items, key=lambda i: i.saved_at, reverse=True)


def progress(items: list[SavedItem], store: Store) -> str:
    states = [store.status_of(i.activity_id) or "new" for i in items]
    done, fetched, failed = states.count("written"), states.count("fetched"), states.count("failed")
    open_ = len(items) - done - fetched - failed
    oldest_open = next((i.saved_at[:10] for i, s in zip(reversed(items), reversed(states)) if s in ("new", "fetched")), "–")
    text = f"Progress: {done}/{len(items)} done · {fetched} waiting for analysis · {open_} open"
    text += f" · {failed} not retrievable" if failed else ""
    return text + (f" · oldest open post saved on {oldest_open}" if open_ or fetched else " · ✅ time range complete")


def open_in_range(items: list[SavedItem], store: Store) -> int:
    return sum(store.status_of(i.activity_id) in (None, "new", "fetched") for i in items)


def prepare(source: str, time_range: str, fetcher: str, limit: int, vault: Path, store: Store) -> list[str]:
    items = saved_in_range(source, time_range)
    log.info("%d saved posts in time range, %d of them new in the database", len(items), store.add_saved(items))
    # New ones first; previously failed ones only when no new ones are left (otherwise they block every round)
    todo = [i for s in ("new", "failed") for i in items if store.status_of(i.activity_id) == s]
    attempted = [i for i in todo if not load_cached(i.activity_id)][:limit]
    pause = (0, 0) if fetcher == "dummy" else (5, 10)
    posts = enrich(todo, FETCHERS[fetcher](), limit=limit, pause=pause)
    found = {p.activity_id for p in posts}
    for item in attempted:
        if item.activity_id not in found:
            store.set_status(item.activity_id, "failed")
            log.warning("Not retrievable (probably not public): %s", item.url)
    for post in posts:
        post.local_images = download_images(post, vault / "Assets" / "linkedin")
        save_cached(post)
        store.set_status(post.activity_id, "fetched")
    return [p.activity_id for p in posts]


def pending(store: Store) -> list[str]:
    return [i for i in store.with_status("fetched") if not (analysis_dir() / f"{i}.json").exists()]


def publish(vault: Path, store: Store) -> list[str]:
    written = []
    for path in sorted(analysis_dir().glob("*.json")):
        analysis = from_dict(Analysis, json.loads(path.read_text(encoding="utf-8")))
        if store.status_of(analysis.activity_id) == "written":
            continue
        post = load_cached(analysis.activity_id)
        if not post:
            log.warning("Analysis %s without cached post – skipped", path.name)
            continue
        rel = write_post(vault, post, analysis)
        store.set_status(analysis.activity_id, "written", note_path=rel)
        written.append(rel)
    return written


def demo(vault: Path) -> None:
    """Isolated full run: separate data directory, dummy source, dummy analyses."""
    data = vault.parent / f"{vault.name}-data"
    shutil.rmtree(data, ignore_errors=True)
    os.environ["LI_DATA_DIR"] = str(data)  # the demo must not touch real data
    store = Store(data / "state.sqlite")
    init_vault(vault)
    ids = prepare("dummy", "2026-08-01..2026-12-31", "dummy", 10, vault, store)  # fixed range: demo output must not depend on today's date
    analyses = json.loads(files("li_obsidian").joinpath("fixtures/dummy_analyses.json").read_text(encoding="utf-8"))
    analysis_dir().mkdir(parents=True, exist_ok=True)
    for a in analyses:
        if a["activity_id"] in ids:
            (analysis_dir() / f"{a['activity_id']}.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    for rel in publish(vault, store):
        print(rel)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "prepare", "analyze", "publish", "pending", "status", "demo", "check"])
    ap.add_argument("--source", choices=SOURCES, default="dma")
    ap.add_argument("--range", default="3m", help="e.g. 3m, 90d, 2026-08-01..2026-11-15")
    ap.add_argument("--fetcher", choices=FETCHERS, default="public")
    ap.add_argument("--limit", type=int, default=10, help="max. new posts per run")
    ap.add_argument("--batches", type=int, default=1, help="run only: number of rounds, 0 = until the time range is complete")
    ap.add_argument("--model", default=None, help="Claude model for analyze (default: CLI setting)")
    ap.add_argument("--vault", type=Path, default=None)
    args = ap.parse_args()
    vault = args.vault or config.vault_dir()

    if args.cmd == "demo":
        return demo(vault)
    if args.cmd == "check":
        return print(f"LinkedIn API (saved posts): {domain_status()}")
    store = Store()
    if args.cmd == "run":
        batch = 0
        while args.batches == 0 or batch < args.batches:
            batch += 1
            print(f"\n=== Round {batch}{'/' + str(args.batches) if args.batches else ' (until everything is done)'} ===", flush=True)
            fetched = prepare(args.source, args.range, args.fetcher, args.limit, vault, store)
            analyze(pending(store), analysis_dir(), vault, args.model)
            written = publish(vault, store)
            for rel in written:
                print("  +", rel)
            items = saved_in_range(args.source, args.range)
            print(progress(items, store), flush=True)
            if not open_in_range(items, store):
                break
            if not fetched and not written:  # only non-retrievable posts left -> avoid an endless loop
                print("No further progress possible – the rest is not retrievable.")
                break
    elif args.cmd == "prepare":
        ids = prepare(args.source, args.range, args.fetcher, args.limit, vault, store)
        print(f"{len(ids)} posts ready for analysis -> next: python -X utf8 -m li_insights analyze")
    elif args.cmd == "analyze":
        done = analyze(pending(store), analysis_dir(), vault, args.model)
        print(f"{len(done)} analyses done -> next: python -X utf8 -m li_insights publish")
    elif args.cmd == "pending":
        for i in pending(store):
            print(json.dumps(to_dict(load_cached(i)), ensure_ascii=False))
    elif args.cmd == "publish":
        for rel in publish(vault, store):
            print(rel)
    else:
        print(f"Time range {args.range} ({args.source}): " + progress(saved_in_range(args.source, args.range), store))
        print(json.dumps({"database_total": store.stats(), "vault": str(vault)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
