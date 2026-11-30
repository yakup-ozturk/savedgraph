"""python -m li_core range 3m | python -m li_core id <url> | python -m li_core config"""
import sys

from li_core import config
from li_core.ids import activity_id, posted_at
from li_core.timerange import parse_range


def main() -> None:
    cmd, *args = sys.argv[1:] or ["config"]
    if cmd == "range":
        r = parse_range(args[0] if args else "3m")
        print(f"{r.start} .. {r.end}")
    elif cmd == "id":
        act = activity_id(args[0])
        print(act, posted_at(act))
    else:
        print(f"ROOT  {config.ROOT}\nDATA  {config.data_dir()}\nVAULT {config.vault_dir()}\nTOPICS {len(config.topics())}")


if __name__ == "__main__":
    main()
