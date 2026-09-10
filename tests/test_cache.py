import json
import tempfile
import time
import unittest
from pathlib import Path

from tmux_codex_status.cache import read_cache, write_cache


class CacheTest(unittest.TestCase):
    def test_round_trip_and_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "limits.json"
            result = {"rateLimits": {"limitId": "codex"}}
            write_cache(path, result)
            self.assertEqual(read_cache(path, 60), result)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_expired_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.json"
            path.write_text(json.dumps({"fetchedAt": time.time() - 100, "result": {"ok": True}}))
            self.assertIsNone(read_cache(path, 10))
            self.assertEqual(read_cache(path), {"ok": True})


if __name__ == "__main__":
    unittest.main()

