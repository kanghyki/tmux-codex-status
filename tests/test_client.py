import json
import os
import stat
import tempfile
import textwrap
import unittest
from pathlib import Path

from tmux_codex_status.client import fetch_rate_limits


class ClientTest(unittest.TestCase):
    def test_app_server_handshake(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory) / "codex"
            fake.write_text(
                textwrap.dedent(
                    """\
                    #!/usr/bin/env python3
                    import json, sys
                    messages = [json.loads(sys.stdin.readline()) for _ in range(3)]
                    assert messages[0]["method"] == "initialize"
                    assert messages[1]["method"] == "initialized"
                    assert messages[2]["method"] == "account/rateLimits/read"
                    print(json.dumps({"id": 1, "result": {"userAgent": "test"}}), flush=True)
                    print(json.dumps({"id": 2, "result": {"rateLimits": {"limitId": "codex", "primary": {"usedPercent": 12}}}}), flush=True)
                    """
                ),
                encoding="utf-8",
            )
            fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
            result = fetch_rate_limits(timeout=1, executable=os.fspath(fake))
            self.assertEqual(result["rateLimits"]["primary"]["usedPercent"], 12)


if __name__ == "__main__":
    unittest.main()

