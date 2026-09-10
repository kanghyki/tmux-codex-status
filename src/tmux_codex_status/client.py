"""Small stdio client for the stable Codex app-server account API."""

from __future__ import annotations

import json
import os
import select
import shutil
import subprocess
import time
from typing import Any


class CodexError(RuntimeError):
    """Raised when Codex cannot return rate-limit data."""


def fetch_rate_limits(timeout: float = 5.0, executable: str | None = None) -> dict[str, Any]:
    codex = executable or os.environ.get("TMUX_CODEX_STATUS_CODEX") or shutil.which("codex")
    if not codex:
        raise CodexError("codex executable was not found")

    try:
        process = subprocess.Popen(
            [codex, "app-server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
    except OSError as exc:
        raise CodexError(f"could not start codex: {exc}") from exc

    assert process.stdin is not None
    assert process.stdout is not None
    messages = (
        {
            "method": "initialize",
            "id": 1,
            "params": {
                "clientInfo": {
                    "name": "tmux_codex_status",
                    "title": "tmux-codex-status",
                    "version": "0.1.0",
                }
            },
        },
        {"method": "initialized", "params": {}},
        {"method": "account/rateLimits/read", "id": 2},
    )

    try:
        for message in messages:
            process.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
        process.stdin.flush()

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            ready, _, _ = select.select([process.stdout], [], [], max(0, deadline - time.monotonic()))
            if not ready:
                break
            line = process.stdout.readline()
            if not line:
                break
            try:
                response = json.loads(line)
            except json.JSONDecodeError:
                continue
            if response.get("id") != 2:
                continue
            if "error" in response:
                message = response["error"].get("message", "unknown app-server error")
                raise CodexError(message)
            result = response.get("result")
            if not isinstance(result, dict) or not result.get("rateLimits"):
                raise CodexError("Codex returned no ChatGPT rate-limit data")
            return result
        raise CodexError(f"Codex app-server did not respond within {timeout:g}s")
    finally:
        process.stdin.close()
        if process.poll() is None:
            process.terminate()
        try:
            process.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        process.stdout.close()
