"""No extra packages, network, private inputs or real model queries."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.inputs import ROOT, restore, manifest


class TestLab(unittest.TestCase):
    def invoke(self, *args, ok=True):
        proc = subprocess.run([sys.executable, str(ROOT / "lab.py"), *args],
                              text=True, capture_output=True, cwd=self.base)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr + proc.stdout)
        return proc

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def test_all_fourteen(self):
        self.invoke("run", "--out", "first")
        out = self.base / "first" / "screen_run"
        data = json.loads((out / "host_results.json").read_text())
        self.assertEqual(list(data), [f"{i:02}" for i in range(1, 15)])
        for value in data.values():
            self.assertEqual(value["model_calls"], 0)
            self.assertEqual(value["seed"], 20261213)
        self.assertEqual(sum(data["01"]["output"]["correct_histogram"].values()), 462)
        self.assertEqual(len(data["06"]["output"]), 8)
        self.assertAlmostEqual(data["12"]["output"][0]["max_fit_error"], .0064)
        self.assertEqual(len(data["13"]["output"]), 32)
        with (out / "worlds_14.csv").open() as f:
            self.assertEqual(len(list(csv.DictReader(f))), 240)
        for key, count in [("04", 36), ("08", 9)]:
            entries = (out / f"public_{key}.jsonl").read_text().splitlines()
            self.assertEqual(len(entries), count)
            self.assertTrue(all(set(json.loads(entry)) == {"id", "prompt"} for entry in entries))

    def test_repeat_and_protect(self):
        for name in ("a", "b"):
            self.invoke("run", "06", "13", "--seed", "5", "--out", name)
        path = Path("screen_run/host_results.json")
        first = (self.base / "a" / path).read_bytes()
        self.assertEqual(first, (self.base / "b" / path).read_bytes())
        self.assertEqual(list(json.loads(first)), ["06", "13"])
        self.invoke("run", "01", "--out", "a", ok=False)
        self.assertEqual(first, (self.base / "a" / path).read_bytes())
        self.invoke("run", "15", "--out", "bad", ok=False)
        self.assertFalse((self.base / "bad").exists())

    def test_restore_rejects_invalid_input_before_writing(self):
        archive = self.base / "bad.zip"
        for names in [list(manifest()), ["../unsafe"]]:
            with ZipFile(archive, "w") as z:
                for name in names:
                    z.writestr(name, "invalid")
            with self.assertRaises(ValueError):
                restore(archive, root=self.base)
        self.assertEqual(list(self.base.iterdir()), [archive])


if __name__ == "__main__":
    unittest.main()
