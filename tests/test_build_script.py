"""The options that the image build refuses before it writes a file."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "crownos-iso/scripts/build-mac-intel.sh"


@unittest.skipUnless(SCRIPT.exists(), "no crownos-iso checkout")
class BuildScript(unittest.TestCase):
    def assert_refused(self, problem: str, *options: str, platform: str = "mac-intel"):
        result = subprocess.run([SCRIPT, *options], check=False, capture_output=True, text=True,
                                env={**os.environ, "CROWNOS_PLATFORM": platform})
        self.assertEqual(result.returncode, 1)
        self.assertIn(problem, result.stderr)

    def test_wrong_platforms_and_options_are_refused(self):
        self.assert_refused("set CROWNOS_PLATFORM to mac-intel", platform="x86_64")
        self.assert_refused("unknown argument", "--force")
        self.assert_refused("must be 1 to 22", "--squashfs-level", "0")
        with tempfile.TemporaryDirectory() as empty:
            self.assert_refused("no crownos-mac-intel checkout", "--siblings", empty)


if __name__ == "__main__":
    unittest.main()
