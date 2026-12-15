"""Run the small proof audits offline. The longer baseline remains opt-in."""
from pathlib import Path
import subprocess
import sys
import unittest


class TestDiffusion13(unittest.TestCase):
    def test_adversarial_certificate(self):
        root = Path(__file__).resolve().parents[1]
        audit = root / "study" / "diffusion13" / "audit" / "run.py"
        subprocess.run([sys.executable, "-B", str(audit)], cwd=root, check=True)
