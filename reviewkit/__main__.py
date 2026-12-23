"""Command-line entry point; commands register themselves independently."""
import argparse
import importlib
import pkgutil
import sys

from . import commands
from .core import ReviewError


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m reviewkit", description="Offline authorization evidence review")
    subs = parser.add_subparsers(dest="command", required=True)
    for item in sorted(pkgutil.iter_modules(commands.__path__), key=lambda entry: entry.name):
        if not item.name.startswith("_"):
            importlib.import_module(f"{commands.__name__}.{item.name}").register(subs)
    args = parser.parse_args(argv)
    try:
        return args.run(args) or 0
    except (ReviewError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
