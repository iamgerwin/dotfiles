"""Keep the Orca app distinct from the unrelated Plotly cask."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class OrcaInstallTests(unittest.TestCase):
    def test_vendor_cask(self):
        for name in ("Brewfile", "Brewfile.lock.commented"):
            with self.subTest(name=name):
                entries = [line.partition("#")[0].strip()
                           for line in (ROOT / name).read_text().splitlines()]
                self.assertEqual([e for e in entries if 'orca"' in e], [
                    'tap "stablyai/orca"', 'cask "stablyai/orca/orca"',
                ])
        guide = (ROOT / "docs/ai-tools/INSTALLATION.md").read_text()
        self.assertIn("brew install --cask stablyai/orca/orca", guide)
        self.assertNotRegex(guide, r"brew install (?:--cask )?orca\b")
