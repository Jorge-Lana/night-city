"""Exercise the CLI and fail-closed output path without network access."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from night_city.__main__ import generate
from night_city.validate import validate_file


class GenerationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.target = Path(directory.name) / "output.svg"

    def test_offline_cli(self):
        subprocess.run(
            [sys.executable, "-B", "-m", "night_city", "--demo", "--username", "octocat",
             "--theme", "aurora", "--output", str(self.target)],
            check=True, env={},
        )
        validate_file(self.target, "octocat")
        self.assertIn('data-theme="aurora"', self.target.read_text())

    @patch.dict(os.environ, GH_TOKEN="example-token")
    @patch("night_city.__main__.fetch_activity", return_value=([0] * 51 + [140], 27))
    def test_generation_keeps_token_out_of_output(self, fetch):
        generate("octocat", "sunset", self.target)
        fetch.assert_called_once_with("octocat", "example-token")
        validate_file(self.target, "octocat")
        svg = self.target.read_text()
        self.assertNotIn("example-token", svg)
        self.assertIn("27 calendar contributions", svg)

    @patch("night_city.__main__.fetch_activity", side_effect=RuntimeError("unavailable"))
    def test_errors_preserve_last_good_output(self, fetch):
        self.target.write_bytes(b"previous")
        with self.assertRaises(RuntimeError):
            generate("octocat", "midnight", self.target)
        with patch("night_city.__main__.render_svg", return_value="<svg/>"):
            with self.assertRaises(ValueError):
                generate("octocat", "midnight", self.target, demo=True)
        self.assertEqual(self.target.read_bytes(), b"previous")

    @patch("night_city.__main__.fetch_activity")
    def test_bad_inputs_rejected_before_query(self, fetch):
        for name, theme in [("octocat", "other"), ("<octocat>", "sunset")]:
            with self.assertRaises(ValueError):
                generate(name, theme, self.target)
        fetch.assert_not_called()
        self.assertFalse(self.target.exists())
