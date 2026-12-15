"""Fourth-round exact checks and negative controls. Lean runs separately."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class TestDiffusionExtrema(unittest.TestCase):
    work = Path(__file__).resolve().parents[1] / "study" / "diffusion13" / "extrema"

    def test_finite_checks(self):
        subprocess.run([sys.executable, "-B", str(self.work / "verify.py")], check=True)

    def test_kernel(self):
        result = subprocess.run([sys.executable, "-B", str(self.work / "kernel" / "verify.py")],
                                capture_output=True, check=True, text=True)
        self.assertEqual(json.loads(result.stdout),
                         dict(corners=65, folds=4, invariants=15,
                              ledger=18, quantitative=15, root_cases=5))

    def test_rejects_corrupted_proofs(self):
        for name in ("corners", "folds", "ledger"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp) / "kernel"
                shutil.copytree(self.work / "kernel", work)
                path = work / (name + ".json")
                data = json.loads(path.read_text(encoding="utf-8"))
                if name == "corners":
                    data["slack"][0][0][0] += 1
                elif name == "folds":
                    data["terminal-group"]["step"]["P"] = "P*(1+x)/3"
                else:
                    data["branch-union"][2] = "1"
                path.write_text(json.dumps(data), encoding="utf-8")
                result = subprocess.run([sys.executable, "-B", "verify.py"], cwd=work,
                                        capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("ValueError", result.stderr)
