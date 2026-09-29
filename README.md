# tmux-codex-status

<img width="708" height="93" alt="image" src="https://github.com/user-attachments/assets/e1942f3a-8f25-4e5c-b034-454605902a13" />

Show the remaining Codex quota in your tmux status line:

```text
Codex 5h 75% · 7d 40%
```

The tool talks to the authenticated Codex CLI through its documented app-server protocol. It does not
read or store your access token. A private 60-second cache prevents tmux from starting Codex on every
status redraw.

## Requirements

- Python 3.9+
- `codex` on `PATH`, authenticated with a ChatGPT-backed account
- tmux 3.x

## Install as a tmux plugin

Clone the repository, then add this line to `~/.tmux.conf`:

```tmux
run-shell "/absolute/path/to/tmux-codex-status/tmux-codex-status.tmux"
```

Reload the configuration:

```sh
tmux source-file ~/.tmux.conf
```

With TPM, add the plugin and press `prefix + I`:

```tmux
set -g @plugin 'kanghyki/tmux-codex-status'
```

The plugin places the Codex segment at the start of `status-right`, with a coloured block matching
powerline-style themes. It appears to the left of Git and other theme widgets. When available, reset
times appear beside each window in your local timezone: `5h 75% (HH:MM) · 7d 40% (MM/DD HH:MM)`.
The 5-hour window also includes the date when its reset falls on another day. Results are cached
for 60 seconds. Options must be set before TPM is initialized:

```tmux
set -g @codex-status-interval 120
set -g @codex-status-marker '▒'
set -g @codex-status-marker-colour '#83a598'
```

## Use the CLI

```sh
./bin/tmux-codex-status
./bin/tmux-codex-status --used
./bin/tmux-codex-status --reset
./bin/tmux-codex-status --json
./bin/tmux-codex-status --refresh --strict
```

Useful environment variables are `TMUX_CODEX_STATUS_CACHE_TTL`, `TMUX_CODEX_STATUS_LIMIT_ID`,
`TMUX_CODEX_STATUS_LABEL`, `TMUX_CODEX_STATUS_CODEX`, and `TMUX_CODEX_STATUS_CACHE`.

If Codex is temporarily unavailable, the CLI uses the last cached response. With no cache it renders
`Codex --`, keeping the tmux status command quiet. Use `--strict` for diagnostics and a non-zero exit.

## Development

```sh
make check
```

See [docs/architecture.md](docs/architecture.md) for the design decisions and boundaries.

## License

MIT
