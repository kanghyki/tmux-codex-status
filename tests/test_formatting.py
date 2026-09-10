import unittest

from tmux_codex_status.formatting import duration_label, format_status, tmux_colour


RESULT = {
    "rateLimits": {
        "limitId": "codex",
        "primary": {"usedPercent": 25, "windowDurationMins": 300, "resetsAt": 1_900_000_000},
        "secondary": {"usedPercent": 60, "windowDurationMins": 10080, "resetsAt": 1_900_000_000},
    }
}


class FormattingTest(unittest.TestCase):
    def test_duration_labels(self):
        self.assertEqual(duration_label(300), "5h")
        self.assertEqual(duration_label(10080), "7d")
        self.assertEqual(duration_label(45), "45m")

    def test_remaining_status(self):
        self.assertEqual(format_status(RESULT), "Codex 5h 75% left · 7d 40% left")

    def test_used_status(self):
        self.assertEqual(format_status(RESULT, show_used=True), "Codex 5h 25% used · 7d 60% used")

    def test_tmux_thresholds_use_remaining_capacity(self):
        status = format_status(RESULT, tmux_colours=True)
        self.assertIn("#[fg=green]5h 75% left#[default]", status)
        self.assertIn("#[fg=yellow]7d 40% left#[default]", status)
        self.assertEqual(tmux_colour(19), "red")


if __name__ == "__main__":
    unittest.main()

