"""Offline entry point for the collective decision experiments (Python 3.10+)."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import subprocess
import sys
from zipfile import BadZipFile

from tools.inputs import ROOT, restore
from tools.replay import RUNS, replay

IDS = range(1, 15)
DEFAULT_SEED = 20261213


def parser():
    cli = argparse.ArgumentParser(description="Collective Decision Lab")
    commands = cli.add_subparsers(dest="task", required=True)
    commands.add_parser("list", help="show the fourteen research questions")
    run = commands.add_parser("run", help="offline screening, all ideas by default")
    run.add_argument("ids", nargs="*", type=int, metavar="NN")
    run.add_argument("--seed", default=DEFAULT_SEED, type=int)
    rerun = commands.add_parser("replay", help="recompute a study in an isolated folder")
    rerun.add_argument("name", choices=sorted(RUNS))
    for sub in (run, rerun):
        sub.add_argument("--out", type=Path, help="new directory, defaults to runs/<UTC timestamp>-<task>")
    commands.add_parser("verify", help="check plans, navigation, optional inputs and saved results")
    commands.add_parser("restore", help="verify and place optional offline tables").add_argument("archive", type=Path)
    return cli


def main():
    cli = parser()
    args = cli.parse_args()
    if not __debug__:
        cli.error("Do not disable Python assertions for research checks.")
    if args.task == "list":
        for i in IDS:
            page = ROOT / f"ideas/{i:02}/README.md"
            print(page.read_text(encoding="utf-8").splitlines()[0].removeprefix("# "))
        return
    if args.task == "verify":
        from tools.checks import check
        check()
        return
    if args.task == "restore":
        restore(args.archive)
        return
    if args.task == "run":
        ids = sorted(set(args.ids or IDS))
        if not all(i in IDS for i in ids):
            cli.error("Expected an idea number between 01 and 14.")
        label = "screen-" + ("all" if len(ids) == len(IDS) else "-".join(f"{i:02}" for i in ids))
    else:
        label = args.name
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    dest = (args.out or ROOT / "runs" / f"{stamp}-{label}").resolve()
    dest.mkdir(parents=True, exist_ok=False)
    print(f"Output directory: {dest}", flush=True)
    record = {"task": label, "started_utc": stamp, "python": platform.python_version(), "status": "started"}
    if args.task == "run":
        record.update(ids=ids, seed=args.seed)
    meta = dest / "run.json"

    def save():
        meta.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    save()
    try:
        if args.task == "run":
            from screening.screen import run
            run(ids, args.seed, dest / "screen_run")
        else:
            replay(args.name, dest)
    except BaseException:
        record["status"] = "failed"
        save()
        raise
    record["status"] = "complete"
    save()


if __name__ == "__main__":
    try:
        main()
    except (OSError, BadZipFile, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"lab: {exc}")
