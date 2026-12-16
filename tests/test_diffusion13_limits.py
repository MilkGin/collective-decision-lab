"""Offline proof checks for the third Problem 13 manuscript."""
from pathlib import Path
import subprocess
import sys
import unittest


class TestDiffusionLimits(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]
    work = root / "study" / "diffusion13" / "limits"

    def test_certificate(self):
        subprocess.run([sys.executable, "-B", str(self.work / "verify.py")],
                       cwd=self.root, check=True)

    def test_solver(self):
        result = subprocess.run([sys.executable, "-B", str(self.work / "formal" / "verify.py"),
                                 "--allow-missing"], cwd=self.root, check=True,
                                capture_output=True, text=True)
        if "SKIP" in result.stdout or "SKIP" in result.stderr:
            self.skipTest("No Z3 executable or system library.")
        self.assertIn("100 solver replies checked", result.stdout)
