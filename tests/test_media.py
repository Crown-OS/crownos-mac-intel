"""The model gate and the macOS protection of the Intel Mac image."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/mac-media"
RULES = ROOT / "airootfs/etc/udev/rules.d/70-crownos-mac-storage.rules"
APPLE_PARTITIONS = {
    "APFS": "7c3457ef-0000-11aa-aa11-00306543ecac",
    "HFS+": "48465300-0000-11aa-aa11-00306543ecac",
    "Core Storage": "53746f72-6167-11aa-aa11-00306543ecac",
    "recovery": "426f6f74-0000-11aa-aa11-00306543ecac",
}
OTHER_PARTITIONS = {
    "EFI": "c12a7328-f81f-11d2-ba4b-00a0c93ec93b",
    "Linux": "0fc63daf-8483-4772-8e79-3d69d8477de4",
    "Microsoft": "ebd0a0a2-b9e5-4433-87c0-68b6b72699c7",
}


class MacMedia(unittest.TestCase):
    def run_script(self, *arguments: str, descriptor: str | None = None) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "media.toml")
            path.write_text(descriptor or (ROOT / "media.toml").read_text())
            return subprocess.run([sys.executable, SCRIPT, *arguments, "--descriptor", path],
                                  check=False, capture_output=True, text=True)

    def test_a_testing_image_has_no_t2_model(self):
        models = self.run_script("models").stdout.split()
        self.assertIn("MacBookPro14,1", models)
        t2 = re.compile(r"MacBookPro1[56],|MacBookAir[89],|Macmini8,|iMacPro1,|iMac20,|MacPro7,")
        self.assertEqual([model for model in models if t2.match(model)], [])

    def test_a_stable_image_needs_recorded_evidence(self):
        result = self.run_script("models", "--channel", "stable")
        self.assertEqual((result.returncode, result.stdout), (1, ""))
        verified = (ROOT / "media.toml").read_text().replace('"candidate"', '"verified"', 1)
        self.assertIn("needs evidence", self.run_script("check", descriptor=verified).stderr)

    def test_wrong_models_are_refused(self):
        original = (ROOT / "media.toml").read_text()
        cases = {
            "must stay blocked": original.replace('"MacBook8,1"', '"MacBookPro15,1"', 1).replace(
                '    "MacBookPro15,1", ', "    "),
            "listed twice": original.replace('"MacBook8,1"', '"MacBook9,1"', 1),
            "not an Intel Mac model": original.replace('"MacBook8,1"', '"MacBook*"', 1),
            "not for mac-intel": original.replace('"mac-intel"', '"x86_64"', 1),
        }
        for problem, descriptor in cases.items():
            with self.subTest(problem):
                result = self.run_script("check", descriptor=descriptor)
                self.assertEqual(result.returncode, 1)
                self.assertIn(problem, result.stderr)

    def test_only_apple_partitions_become_read_only(self):
        pattern = re.search(r'ENV\{ID_PART_ENTRY_TYPE\}=="([^"]+)"', RULES.read_text())[1]
        for name, kind in APPLE_PARTITIONS.items():
            self.assertTrue(fnmatchcase(kind, pattern), name)
        for name, kind in OTHER_PARTITIONS.items():
            self.assertFalse(fnmatchcase(kind, pattern), name)

    @unittest.skipUnless(shutil.which("udevadm"), "udevadm is not installed")
    def test_udev_accepts_the_rules(self):
        subprocess.run(["udevadm", "verify", "--no-style", RULES], check=True, capture_output=True)


if __name__ == "__main__":
    unittest.main()
