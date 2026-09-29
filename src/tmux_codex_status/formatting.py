"""Turn app-server rate-limit buckets into a compact status segment."""

from __future__ import annotations

import time
from datetime import datetime
from typing import Any


def duration_label(minutes: int | float | None) -> str:
    if minutes is None:
        return "limit"
    minutes = int(minutes)
    if minutes >= 1440 and minutes % 1440 == 0:
        return f"{minutes // 1440}d"
    if minutes >= 60 and minutes % 60 == 0:
        return f"{minutes // 60}h"
    return f"{minutes}m"


def remaining_percent(window: dict[str, Any]) -> int:
    used = float(window.get("usedPercent", 0))
    return round(max(0.0, min(100.0, 100.0 - used)))


def tmux_colour(percent: int) -> str:
    if percent < 20:
        return "red"
    if percent < 50:
        return "yellow"
    return "green"


def select_limit(result: dict[str, Any], limit_id: str) -> dict[str, Any]:
    limits = result.get("rateLimitsByLimitId")
    if isinstance(limits, dict) and isinstance(limits.get(limit_id), dict):
        return limits[limit_id]
    fallback = result.get("rateLimits")
    return fallback if isinstance(fallback, dict) else {}


def format_status(
    result: dict[str, Any],
    *,
    limit_id: str = "codex",
    label: str = "Codex",
    show_used: bool = False,
    show_reset: bool = False,
    tmux_colours: bool = False,
    now: float | None = None,
) -> str:
    selected = select_limit(result, limit_id)
    windows = [selected.get("primary"), selected.get("secondary")]
    now = time.time() if now is None else now
    chunks: list[str] = []
    for window in windows:
        if not isinstance(window, dict):
            continue
        remaining = remaining_percent(window)
        percent = 100 - remaining if show_used else remaining
        value = f"{duration_label(window.get('windowDurationMins'))} {percent}%" + (" used" if show_used else "")
        if tmux_colours:
            colour_basis = remaining
            value = f"#[fg={tmux_colour(colour_basis)}]{value}#[default]"
        reset_at = window.get("resetsAt") if show_reset else None
        if isinstance(reset_at, (int, float)) and reset_at > now:
            reset_local = datetime.fromtimestamp(reset_at).astimezone()
            date_needed = (
                int(window.get("windowDurationMins") or 0) >= 1440
                or reset_local.date() != datetime.fromtimestamp(now).astimezone().date()
            )
            reset_format = "%m/%d %H:%M" if date_needed else "%H:%M"
            value += f" ({reset_local.strftime(reset_format)})"
        chunks.append(value)

    if not chunks:
        return f"{label} --"
    return f"{label} " + " · ".join(chunks)
