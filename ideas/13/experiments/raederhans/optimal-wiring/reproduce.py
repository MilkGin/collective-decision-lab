"""Reproduce the new results, optionally including old checks and algebra."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import phase, pair, witness, dual, attack


def run():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    arg=argparse.ArgumentParser()
    arg.add_argument("--all", action="store_true", help="include earlier certificates (C++17) and optional SymPy identities")
    arg.add_argument("--python-only", action="store_true", help="include earlier Python checks with no external dependencies")
    args=arg.parse_args()
    results={}
    for test in (phase, pair, witness, dual, attack):
        results[test.__name__]=test.check()
        print("PASS",test.__name__,flush=True)
    assert sum(row["slabs"] for row in results["pair"])==125
    assert results["dual"]["cover"]==dict(coarse=135461, interpolation=23333, max_depth=24)
    assert results["witness"]["cells"]==132 and results["witness"]["order"]==708621
    print(json.dumps(results,indent=2,sort_keys=True),flush=True)
    base=Path(__file__).resolve().parent
    if args.all:
        subprocess.run([sys.executable,"-B","algebra.py"],cwd=base,check=True)
    if args.all or args.python_only:
        subprocess.run([sys.executable,"-B","verify.py"]+([] if args.all else ["--python-only"]),
                       cwd=base, check=True)


if __name__=="__main__":
    run()
