"""Optional offline check of the index against a local base commit."""
import argparse
import os
import re
import subprocess
import sys

EXPERIMENT = re.compile(
    r"(ideas/(?:0[1-9]|1[0-4])/experiments/"
    r"(?=[^/]{1,39}/)[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*/"
    r"[a-z0-9]+(?:-[a-z0-9]+)*)/(.+)"
)
EXCLUDED_DIRS = {"runs", "raw", "cached_inputs", "rebuilt", "recomputed",
                 "screen_run", "pilot_run", "__pycache__"}
EXCLUDED_FILES = {"host_results.json", "letters.csv", "arc.csv", "arc_norm.csv",
                  "hs.csv", "hs_norm.csv", "wg.csv", "mc1.csv", "items.csv"}
EXCLUDED_ENDINGS = (".jsonl", ".zip", ".bundle", ".gz", ".pem", ".key",
                    ".o", ".so", ".exe", ".pyc", ".pyo", ".log", ".parquet")


def git(*args):
    return subprocess.run(
        ["git", *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"},
    ).stdout


def check(base):
    try:
        commit = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip().decode()
    except subprocess.CalledProcessError:
        raise ValueError("Base not found locally. Fetch it first or choose --base REF.") from None
    try:
        git("merge-base", "--is-ancestor", commit, "HEAD")
    except subprocess.CalledProcessError:
        raise ValueError("Stale branch or missing history. Sync HEAD with the base and recheck.") from None

    # Full object IDs let us read the exact staged report even if its working copy changed.
    changes = git("diff", "--cached", "--raw", "--no-abbrev", "--no-renames",
                  "--no-ext-diff", "--no-textconv", "--no-relative",
                  "--ignore-submodules=none", "-z", commit, "--")
    if not changes:
        raise ValueError("Empty diff. Stage a new experiment with git add.")
    records = changes.split(b"\0")[:-1]
    scope = report = None
    for header, name in zip(records[::2], records[1::2]):
        _, mode, _, oid, status = header.split()
        path = name.decode("utf-8")
        if status != b"A" or mode not in (b"100644", b"100755"):
            raise ValueError(f"Only added regular files are allowed: {path!r}")
        match = EXPERIMENT.fullmatch(path)
        if not match:
            raise ValueError(f"Expected ideas/NN/experiments/<login>/<slug>/...: {path!r}")
        folder, relative = match.groups()
        if scope is None:
            scope = folder
            if git("ls-tree", "--full-tree", "-z", commit, "--", folder):
                raise ValueError(f"Experiment already exists on base. Choose a new slug: {folder}")
        elif folder != scope:
            raise ValueError(f"Keep one experiment per submission: {scope} and {folder}")
        parts = relative.casefold().split("/")
        if any(not p or p.startswith(".") or "\\" in p or ":" in p or not p.isprintable() for p in parts):
            raise ValueError(f"Unsafe or hidden path: {path!r}")
        if (EXCLUDED_DIRS.intersection(parts[:-1]) or parts[-1] in EXCLUDED_FILES
                or parts[-1].endswith(EXCLUDED_ENDINGS)):
            raise ValueError(f"Keep raw, private or generated material local: {path!r}")
        if relative == "REPORT.md":
            report = oid.decode()
    if not report or not git("cat-file", "blob", report).decode("utf-8-sig").strip():
        raise ValueError(f"Stage a nonempty {scope}/REPORT.md")
    if git("ls-tree", "--full-tree", commit, "--", "templates/REPORT.md"):
        template = git("rev-parse", commit + ":templates/REPORT.md").strip().decode()
        if report == template:
            raise ValueError("Unfilled report template. Record your results and limitations.")
    return f"{scope}/ | {len(records) // 2} added files | {commit[:12]}..index"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="local base ref (default: origin/main)")
    args = parser.parse_args()
    try:
        summary = check(args.base)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"FAIL | {args.base!r}..index | {exc}", file=sys.stderr)
        return 1
    print(f"OK | base {args.base!r} | {summary}")
    print("Scope and report presence only. Review content, sensitive data and results manually.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
