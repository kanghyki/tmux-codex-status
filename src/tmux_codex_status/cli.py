"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
import os
import sys

from .cache import cache_path, read_cache, write_cache
from .client import CodexError, fetch_rate_limits
from .formatting import format_status


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description="Show Codex usage limits for a tmux status line")
    command.add_argument("--cache-ttl", type=float, default=float(os.getenv("TMUX_CODEX_STATUS_CACHE_TTL", "60")))
    command.add_argument("--timeout", type=float, default=5.0)
    command.add_argument("--limit-id", default=os.getenv("TMUX_CODEX_STATUS_LIMIT_ID", "codex"))
    command.add_argument("--label", default=os.getenv("TMUX_CODEX_STATUS_LABEL", "Codex"))
    command.add_argument("--used", action="store_true", help="show used percent instead of remaining percent")
    command.add_argument("--reset", action="store_true", help="show the primary window reset time")
    command.add_argument("--tmux-colors", action="store_true", help="emit tmux colour directives")
    command.add_argument("--json", action="store_true", help="print the raw app-server result")
    command.add_argument("--refresh", action="store_true", help="ignore a fresh cache entry")
    command.add_argument("--strict", action="store_true", help="fail instead of rendering an unavailable marker")
    return command


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    path = cache_path()
    result = None if args.refresh else read_cache(path, args.cache_ttl)
    error: Exception | None = None

    if result is None:
        try:
            result = fetch_rate_limits(args.timeout)
            write_cache(path, result)
        except (CodexError, OSError) as exc:
            error = exc
            result = read_cache(path)

    if result is None:
        if args.strict:
            print(f"tmux-codex-status: {error or 'rate limits unavailable'}", file=sys.stderr)
            return 1
        print(f"{args.label} --")
        return 0

    if args.json:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    else:
        print(
            format_status(
                result,
                limit_id=args.limit_id,
                label=args.label,
                show_used=args.used,
                show_reset=args.reset,
                tmux_colours=args.tmux_colors,
            )
        )
    return 0

