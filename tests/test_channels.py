"""Check channel selection with a synthetic mix of machine statuses."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/mac-media"

DESCRIPTOR = """
platform = "mac-intel"
architecture = "x86_64"
[[machine]]
name = "Test A"
models = ["MacBook8,1"]
status = "candidate"
[[machine]]
name = "Test B"
models = ["MacBook9,1", "MacBook10,1"]
status = "verified"
evidence = { date = "2026-01-01", release = "test", report = "fixture" }
[[machine]]
name = "Test C"
models = ["MacBookPro15,1"]
status = "blocked"
reason = "Unsupported"
"""


class ChannelSelection(unittest.TestCase):
    def test_stable_excludes_candidates_and_both_channels_exclude_blocked_models(self):
        with tempfile.TemporaryDirectory() as directory:
            descriptor = Path(directory, "media.toml")
            descriptor.write_text(DESCRIPTOR)
            for channel, expected in (
                ("stable", ["MacBook9,1", "MacBook10,1"]),
                ("testing", ["MacBook8,1", "MacBook9,1", "MacBook10,1"]),
            ):
                with self.subTest(channel=channel):
                    result = subprocess.run(
                        [sys.executable, SCRIPT, "models", "--descriptor", descriptor,
                         "--channel", channel],
                        check=True, capture_output=True, text=True,
                    )
                    self.assertEqual(result.stdout.splitlines(), expected)
