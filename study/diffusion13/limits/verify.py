"""Recompute all finite witnesses and compare with the versioned JSON."""
import argparse
import difflib
import json
from pathlib import Path

import arith_check
import construction_check
import density_check
import filter_check
import ghost_check
import path_check
import pulse_check
import rank_check
import reliability_check
import second_check


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", action="store_true", dest="emit",
                        help="Print recomputed JSON to stdout instead of comparing.")
    args = parser.parse_args()
    modules = (arith_check, construction_check, density_check, filter_check, ghost_check,
               path_check, pulse_check, rank_check, reliability_check, second_check)
    results = {module.__name__: module.check() for module in modules}
    actual = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if args.emit:
        print(actual, end="")
        return
    expected = Path(__file__).with_name("certificate.json").read_text(encoding="utf-8")
    if actual != expected:
        print("".join(difflib.unified_diff(expected.splitlines(True), actual.splitlines(True),
                                           fromfile="certificate.json", tofile="recomputed")))
        raise SystemExit("Certificate mismatch")
    print(f"Matched all {len(modules)} exact checks for the precision and threshold manuscript.")


if __name__ == "__main__":
    main()
