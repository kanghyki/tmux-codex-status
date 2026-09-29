#!/usr/bin/env sh
set -eu

plugin_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
interval=$(tmux show-option -gqv @codex-status-interval)
[ -n "$interval" ] || interval=60
marker=$(tmux show-option -gqv @codex-status-marker)
[ -n "$marker" ] || marker='▒'
marker_colour=$(tmux show-option -gqv @codex-status-marker-colour)
[ -n "$marker_colour" ] || marker_colour='#83a598'

case "$interval" in
    *[!0-9]*|'') interval=60 ;;
esac

current_status=$(tmux show-option -gqv status-right)
case "$current_status" in
    *tmux-codex-status*) ;;
    *)
        codex_status="#(TMUX_CODEX_STATUS_CACHE_TTL=$interval '$plugin_dir/bin/tmux-codex-status' --tmux-colors --reset)"
        badge="#[fg=$marker_colour]$marker#[default]"
        tmux set-option -g status-right "$badge $codex_status $current_status"
        ;;
esac
