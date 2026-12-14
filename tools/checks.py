"""Fast, offline checks for reference results, provenance and the project index."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

from tools.inputs import ROOT, verify_inputs, destinations


def read_rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check_links():
    count = 0
    excluded = {".git", "runs", ".venv", "venv", "raw", "recomputed", ".deps", "cached_inputs"}
    for page in ROOT.rglob("*.md"):
        if excluded.intersection(page.relative_to(ROOT).parts):
            continue
        body = page.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^\s)]+)\)", body):
            if target.startswith(("https://", "http://", "#", "mailto:")):
                continue
            path = (page.parent / target.split("#")[0]).resolve()
            if not path.is_relative_to(ROOT) or not path.exists() or path.relative_to(ROOT).as_posix() in destinations():
                raise ValueError(f"Broken or non-portable reference from {page.relative_to(ROOT)} to {target}")
            count += 1
    print(f"Navigation | {count} local links checked")


def check():
    ids = [f"{i:02}" for i in range(1, 15)]
    reviews = read_rows("screening/review.csv")
    assert [r["id"] for r in reviews] == ids and all(all(r.values()) for r in reviews)
    index = (ROOT / "README.md").read_text(encoding="utf-8")
    for key in ids:
        folder = ROOT / "ideas" / key
        page = (folder / "README.md").read_text(encoding="utf-8")
        initial = (folder / "design.md").read_text(encoding="utf-8")
        assert page.splitlines()[0] == initial.splitlines()[0], key
        assert f"python lab.py run {key}" in page and f"ideas/{key}/README.md" in index, key
    counts = [1040, 225, 18, 144, 20000, 16800, 10000, 12, 30, 45, 4816, 101, 906, 9600]
    for key, count in zip(ids, counts):
        f = "successors" if key == "06" else key
        assert len(read_rows(f"screening/{f}.csv")) == count, key
    assert len(read_rows("screening/orbits.csv")) == 842
    print("Screening | 14 project pages, 14 reviews and reference table counts checked")
    plans = [p for d in (ROOT / "study").iterdir() if d.is_dir() for p in d.glob("*.sha256")]
    assert len(plans) >= 7
    for plan in plans:
        for row in plan.read_text(encoding="utf-8").splitlines():
            digest, filename = row.split()
            assert sha256((plan.parent / filename).read_bytes()).hexdigest() == digest, plan
    print(f"Protocols | {len(plans)} original manifests checked")
    check_links()
    n = verify_inputs()
    print(f"Optional inputs | {n} of {len(destinations())} local paths present and verified", flush=True)
    if n == len(destinations()):
        subprocess.run([sys.executable, "study/extra06/verify.py"], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "study/check_report.py"], cwd=ROOT, check=True)
