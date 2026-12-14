"""Exercise the submission command only in temporary local Git repositories."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
NEW = "ideas/06/experiments/Team-7/new-test"
OLD = "ideas/06/experiments/Team-7/first"
REPORT = NEW + "/REPORT.md"


class SubmissionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.env = {**os.environ, "PYTHONPATH": str(ROOT), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": os.devnull}
        for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(k, None)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        self.stage("README.md")
        self.stage("templates/REPORT.md", "Unfilled template")
        self.stage(OLD + "/REPORT.md")
        self.git("commit", "-qm", "base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True).strip()

    def stage(self, path, text="Result"):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        self.git("add", "--", path)

    def invoke(self, expected, *args, ok=False):
        proc = subprocess.run([sys.executable, "-m", "tools.check_submission", *args],
                              cwd=self.repo, env=self.env, capture_output=True, text=True)
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode == 0, ok, output)
        self.assertIn(expected, output)

    def test_committed_plus_index_ignoring_unstaged(self):
        self.stage(REPORT, "结果")
        self.git("commit", "-qm", "report")
        self.invoke(NEW, ok=True)
        self.stage(NEW + "/src/test.py", "raise RuntimeError()")
        (self.repo / REPORT).write_text(" ", encoding="utf-8")
        (self.repo / "README.md").write_text("local", encoding="utf-8")
        self.invoke("2 added files", "--base", "HEAD~1", ok=True)
        self.invoke("already exists", "--base", "HEAD")

    def test_empty_missing_and_blank_report(self):
        self.invoke("Empty diff")
        self.stage(NEW + "/src/REPORT.md")
        self.invoke("nonempty")
        self.stage(REPORT, "\ufeff \n")
        self.invoke("nonempty")

    def test_copied_template_is_not_evidence(self):
        self.stage(REPORT, "Unfilled template")
        self.invoke("Unfilled report template")

    def test_existing_experiment_or_modification(self):
        self.stage(OLD + "/append.csv")
        self.invoke("already exists")
        self.git("restore", "--staged", ".")
        self.stage("README.md", "edited")
        self.stage(REPORT)
        self.invoke("Only added regular files")

    def test_mixed_or_invalid_paths(self):
        for path in ["docs/other.md", ".github/workflows/work.yml", NEW + "-two/result.csv",
                     NEW.replace("06", "15") + "/x", NEW.replace("new-test", "Upper") + "/x"]:
            with self.subTest(path=path):
                self.git("restore", "--staged", ".")
                self.stage(REPORT)
                self.stage(path)
                self.invoke("FAIL")

    def test_private_paths_and_special_modes(self):
        self.stage(REPORT)
        for path in ["raw/data.csv", "runs/file", ".env", ".private/notes", "logs.JSONL", "run.log", "raw.parquet",
                     "answers/ARC_norm.csv", "host_results.json", "letters.csv", "MC1.csv"]:
            with self.subTest(path=path):
                self.stage(NEW + "/" + path)
                self.invoke("FAIL")
                self.git("restore", "--staged", NEW + "/" + path)
        for mode, obj in [("120000", ":README.md"), ("160000", "HEAD")]:
            self.git("update-index", "--add", "--cacheinfo", mode, self.git("rev-parse", obj), NEW + "/link")
            self.invoke("Only added regular files")

    def test_stale_and_missing_base(self):
        upstream = self.git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "next")
        self.git("update-ref", "refs/remotes/origin/main", upstream)
        self.stage(REPORT)
        self.invoke("Sync HEAD")
        self.invoke("Base not found", "--base", "missing")
