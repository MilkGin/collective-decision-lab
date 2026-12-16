"""Compare the adversarial checks with a frozen JSON certificate."""
import argparse
import json
from pathlib import Path

import comb
import critical
import fan
import frontier


def run():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled when auditing the proofs.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true",
                        help="Print a newly computed certificate without comparing it.")
    args = parser.parse_args()
    observed = {part.__name__: part.run() for part in (comb, critical, fan, frontier)}
    if args.show:
        print(json.dumps(observed, indent=2, sort_keys=True))
        return
    frozen = Path(__file__).with_name("certificate.json")
    expected = json.loads(frozen.read_text(encoding="utf-8"))
    if observed != expected:
        raise AssertionError("Audit changed. Compare --show output with certificate.json.")
    print("All four checks matched the exact audit certificate.")


if __name__ == "__main__":
    run()
