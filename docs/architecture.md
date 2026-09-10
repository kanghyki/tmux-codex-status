# Architecture

`tmux-codex-status` is deliberately a small pull-based CLI.

```text
tmux status-right
      |
      v
CLI -> private JSON cache -> formatter
 |          ^
 |          |
 +-> codex app-server (stdio JSONL) -> account/rateLimits/read
```

## Decisions

- Use the documented Codex app-server account API, not credentials or session-log parsing.
- Keep the runtime dependency-free: Python 3.9+ and an authenticated Codex CLI are enough.
- Cache responses for 60 seconds because tmux evaluates status commands repeatedly.
- Keep stale data as a graceful fallback when a refresh fails. No tokens or credentials are cached.
- Show remaining capacity by default. This makes low values visually urgent; `--used` reverses it.
- Emit tmux-native colour directives only when requested because `#()` does not interpret ANSI styling.

## Scope

The initial release targets ChatGPT-backed Codex accounts. API-key-only authentication does not expose
the ChatGPT quota windows through this account endpoint. Multiple metered buckets are supported through
`--limit-id`; `codex` is the default.

Future releases can add a persistent daemon if process startup becomes measurable, richer format
templates, and packaging for Homebrew/AUR after the command contract has stabilized.

