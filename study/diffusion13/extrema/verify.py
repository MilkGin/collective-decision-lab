"""Recompute all finite witnesses and compare with the versioned JSON."""
import argparse
import difflib
import json
from pathlib import Path

import density_check
import lower_check
import networks_check
import structure_check
import tree_check
import upper_check


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", action="store_true", dest="emit",
                        help="Print recomputed JSON to stdout instead of comparing.")
    args = parser.parse_args()
    modules = (density_check, lower_check, networks_check, structure_check,
               tree_check, upper_check)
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
    print(f"Matched all {len(modules)} exact checks for the two extremal manuscripts.")


if __name__ == "__main__":
    main()
