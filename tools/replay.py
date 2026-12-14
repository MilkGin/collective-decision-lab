"""Run research scripts in new directories without touching the recorded results."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

from tools.inputs import ROOT, verify_inputs

# Entries are (working directory, commands, required optional data prefixes).
# Paths and executable names are fixed here. No shell interpolation.
RUNS = {
    "challenges": ("screening", ["screen.py", "pilot.py", "other.py", "puzzles.py",
                                  "diagnostic.py", "worlds.py", "review_build.py"], ()),
    "panels": ("screening", ["panels.py"], ("screening/",)),
    "memory06": ("novelty/checks", ["compare06.py", "stable06.py", "interaction.py",
                                     "audit06.py", "shuffle06.py", "succession.py"], ("novelty/",)),
    "jury06": ("study/jury06", ["replay.py", "replay.py stress", "effects.py",
                                "bridge.py", "interpret.py"], ("study/extra06/",)),
    "holdout06": ("study/confirm06", ["holdout.py", "compare.py"], ("study/confirm06/", "study/extra06/")),
    "audit06": ("study/audit06", ["literal.py"], ("study/extra06/",)),
    "cycle13": ("novelty/checks", ["cycle.py", "disclosure.py", "tolerance.py"], ()),
    "theory13": ("study/theory13", ["bounds.py", "verify.py", "../review13/second_order.py"], ()),
    "trees13": ("study/decision13", ["exact.py", "common.py", "sharpen.py", "summarize.py"], ()),
    "field13": ("study/field13", ["reproduce.sh"], ()),
    "ore13": ("study/ore13", ["evaluate.py"], ()),
    "ore13-full": ("study/ore13", ["compute.sh", "evaluate.py"], ()),
    "screening": ("screening", ["screen.py", "pilot.py", "other.py", "puzzles.py",
                                "diagnostic.py", "worlds.py", "panels.py", "check13.py",
                                "transfer.py", "graph_test.py", "limits.py", "review_build.py",
                                "verify.py"], ("screening/",)),
}


def replay(name, dest):
    work, steps, required = RUNS[name]
    verify_inputs(required)
    src = ROOT / work
    job = dest / work
    # Copy code + protocol, then only the inputs required by this particular run.
    job.mkdir(parents=True)
    for f in src.iterdir():
        if f.suffix in (".py", ".cpp", ".sh", ".md", ".sha256"):
            shutil.copyfile(f, job / f.name)
    if work == "screening":
        shutil.copytree(src / "extras", job / "extras")
        if required:
            for filename in ("letters.csv", "sources.csv"):
                shutil.copyfile(src / filename, job / filename)
    if name == "screening":
        for filename in ("orbits.csv", "large.csv", "batches.csv", "reply.csv", "batches81.csv",
                         "graphs.txt", "graphs.csv", "low.csv"):
            shutil.copyfile(src / filename, job / filename)
    if name == "memory06":
        (job / "data").mkdir()
        shutil.copyfile(src / "data/letters.csv", job / "data/letters.csv")
    if "study/extra06/" in required:
        extra = job.parent / "extra06"
        extra.mkdir()
        for f in (ROOT / "study/extra06").glob("*.csv"):
            shutil.copyfile(f, extra / f.name)
    if name == "audit06":
        reference = job.parent / "jury06"
        reference.mkdir()
        for filename in ("PLAN.md", "PLAN.sha256"):
            shutil.copyfile(ROOT / "study/jury06" / filename, reference / filename)
        for f in (ROOT / "study/jury06").glob("*.csv"):
            shutil.copyfile(f, reference / f.name)
    if name == "holdout06":
        (job / "data").mkdir()
        shutil.copyfile(src / "data/MC1.csv", job / "data/MC1.csv")
    if name == "theory13":
        (job.parent / "review13").mkdir()
        shutil.copyfile(src.parent / "review13/second_order.py", job.parent / "review13/second_order.py")
    if work == "study/ore13":
        for filename in ("features.csv", "predictions.csv", "sparse.csv", "batches.csv", "layouts.txt", "mixing.csv"):
            shutil.copyfile(src / filename, job / filename)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    with (dest / "run.log").open("w", encoding="utf-8") as log:
        for step in steps:
            cmd = ["bash" if step.endswith(".sh") else sys.executable, *step.split()]
            print(f"{work} → {step}", flush=True)
            print(f"$ {step}", file=log, flush=True)
            subprocess.run(cmd, cwd=job, env=env, check=True, stdout=log)
