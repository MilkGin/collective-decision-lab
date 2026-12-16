"""Exact finite checks for the second Problem 13 manuscript."""
from pathlib import Path
import subprocess
import sys
import unittest


class TestDiffusionFrontiers(unittest.TestCase):
    def test_certificate(self):
        root = Path(__file__).resolve().parents[1]
        verify = root / "study" / "diffusion13" / "frontiers" / "verify.py"
        subprocess.run([sys.executable, "-B", str(verify)], cwd=root, check=True)
