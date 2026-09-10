#!/usr/bin/env sh
set -eu

plugin_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
interval=$(tmux show-option -gqv @codex-status-interval)
[ -n "$interval" ] || interval=60
separator=$(tmux show-option -gqv @codex-status-separator)
[ -n "$separator" ] || separator='│'
separator_colour=$(tmux show-option -gqv @codex-status-separator-colour)
[ -n "$separator_colour" ] || separator_colour='#d3869b'

case "$interval" in
    *[!0-9]*|'') interval=60 ;;
esac

current_status=$(tmux show-option -gqv status-right)
case "$current_status" in
    *tmux-codex-status*) ;;
    *)
        codex_status="#(TMUX_CODEX_STATUS_CACHE_TTL=$interval '$plugin_dir/bin/tmux-codex-status' --tmux-colors)"
        divider="#[fg=$separator_colour]$separator#[default]"
        tmux set-option -g status-right " $codex_status $divider $current_status"
        ;;
esac
