"""Command line interface for news-watch."""

from __future__ import annotations

import argparse
import json
from datetime import date

from .core import DEFAULT_FEEDS, watch


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage()
        raise ValueError(message)


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(prog="news-watch", description="Find dated, cited RSS items about a topic.")
    parser.add_argument("topic", help="brand, person, product, event or subject to watch")
    parser.add_argument("--feed", action="append", dest="feeds", help="public RSS/Atom URL (repeatable)")
    parser.add_argument("--limit", type=int, default=10, help="maximum matching items (1-100)")
    parser.add_argument("--json", action="store_true", help="emit JSON (the default)")
    try:
        args = parser.parse_args(argv)
        items, errors = watch(args.topic, args.feeds or DEFAULT_FEEDS, args.limit)
    except (ValueError, OSError) as exc:
        print(json.dumps({"status": "usage_error", "error": str(exc)}))
        return 64
    payload = {
        "status": "ok" if items else ("feed_error" if errors and not args.feeds else "no_matches"),
        "topic": args.topic,
        "run_date": date.today().isoformat(),
        "feeds": args.feeds or DEFAULT_FEEDS,
        "matches": items,
        "errors": errors,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if items:
        return 0
    return 2 if errors and not items else 1
