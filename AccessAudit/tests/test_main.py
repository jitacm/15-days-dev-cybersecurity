"""Menu regression tests with simulated input."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest import mock

import main


def run_menu(*answers: str) -> str:
    """Replay menu answers and return everything printed."""
    output = io.StringIO()
    with mock.patch("builtins.input", side_effect=answers):
        with contextlib.redirect_stdout(output):
            main.main()
    return output.getvalue()


class MenuTests(unittest.TestCase):
    def test_unresolved_home_returns_to_menu(self):
        error = RuntimeError("Could not determine home directory.")
        with mock.patch.object(Path, "expanduser", side_effect=error):
            output = run_menu("1", "~unknown/shared", "4")
        self.assertIn("unable to resolve the home directory", output)
        self.assertIn("Goodbye.", output)

    def test_unresolved_home_clears_previous_summary(self):
        error = RuntimeError("Could not determine home directory.")
        with mock.patch.object(Path, "expanduser", side_effect=error):
            output = run_menu("2", "1", "~unknown", "3", "4")
        self.assertEqual(output.count("SCAN SUMMARY"), 1)
        self.assertIn("Run a successful scan first.", output)

    def test_resolved_home_is_scanned(self):
        samples = main.ROOT / "samples"
        with mock.patch.object(Path, "expanduser", return_value=samples):
            output = run_menu("1", "~", "4")
        self.assertIn("SCAN SUMMARY", output)
        self.assertNotIn("Scan failed", output)


if __name__ == "__main__":
    unittest.main()
