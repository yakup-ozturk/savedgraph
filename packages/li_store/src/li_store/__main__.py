"""python -m li_store              – Statusübersicht
python -m li_store list analyzed  – IDs mit diesem Status
python -m li_store reset <id>     – Post erneut verarbeiten lassen (Status -> fetched)"""
import sys

from li_store import Store


def main() -> None:
    store = Store()
    cmd, *args = sys.argv[1:] or ["stats"]
    if cmd == "list":
        print("\n".join(store.with_status(*(args or ["new"]))))
    elif cmd == "reset":
        store.set_status(args[0], "fetched")
        print(f"{args[0]} -> fetched")
    else:
        stats = store.stats()
        for status, n in sorted(stats.items()):
            print(f"{status:10s} {n}")
        print(f"{'gesamt':10s} {sum(stats.values())}")


if __name__ == "__main__":
    main()
