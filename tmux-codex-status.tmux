#!/usr/bin/env sh
set -eu

plugin_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
interval=$(tmux show-option -gqv @codex-status-interval)
[ -n "$interval" ] || interval=60

case "$interval" in
    *[!0-9]*|'') interval=60 ;;
esac

current_status=$(tmux show-option -gqv status-right)
case "$current_status" in
    *tmux-codex-status*) ;;
    *) tmux set-option -ag status-right " #(TMUX_CODEX_STATUS_CACHE_TTL=$interval '$plugin_dir/bin/tmux-codex-status' --tmux-colors)" ;;
esac
