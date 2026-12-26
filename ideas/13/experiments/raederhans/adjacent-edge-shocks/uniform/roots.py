"""Exact verification for the original, common-per-pair model. Python 3."""
from argparse import ArgumentParser
from fractions import Fraction as Q
import json
from math import comb
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
library = runpy.run_path(str(HERE.parent/"reversals"/"roots.py"))


def verify(n, path):
    a, b = json.loads(path.read_text())
    u = n*comb(n-1, 2)-4*(n-2)
    e = 3*comb(n-1, 2)-5
    counts = []
    for i, row in enumerate((a, b)):
        assert len(row) == u+i+1
        assert all(type(w) is int for w in row) and sum(row) == 1
        assert not any(row[:e+i]) and row[e+i] == (6*(n-3) if i else 8)
        count = library["powers"](row)
        assert all(0 <= y <= comb(u+i,j) for j,y in enumerate(count))
        counts.append(count)
    if n <= 14:
        data = json.loads((HERE.parent/"finite"/f"n{n}.json").read_text())
        assert (a, b) == (data["matching"], data["adjacent"])
    elif n <= 16:
        data = json.loads((HERE.parent/"reversals"/f"b{n}.json").read_text())
        assert [a, b] == data
    # Directly form the difference counts. The A side has one dummy shock.
    ca, cb = counts
    diff = [x+y-z for x,y,z in zip(ca+[0], [0]+ca, cb, strict=True)]
    runs, last = [], 0
    for j, x in enumerate(diff):
        if not x:
            continue
        sign = 1 if x > 0 else -1
        if last != sign:
            runs.append((j, sign))
            last = sign
    assert [s for j,s in runs] == [1,-1,1]
    assert sum(diff) < 0
    brackets = library["brackets"](a, b, False)
    assert 0 < brackets[0][0] < brackets[0][1] < 5*10**7
    assert 5*10**7 < brackets[1][0] < brackets[1][1] < 10**8
    for (lo, hi), s in zip(brackets, (1, -1)):
        assert hi == lo+1
        for point, expected in ((lo,s), (hi,-s)):
            x = Q(10**8-point,point)
            assert expected*library["value"](diff,x) > 0
    print(f"n={n}, degrees <= {u},{u+1}, runs {runs}, "
          f"last nonzero {max(i for i,x in enumerate(diff) if x)}")
    print("open intervals / 10^8", brackets, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("orders", type=int, nargs="*", default=[17])
    parser.add_argument("--dir", type=Path, default=HERE)
    args = parser.parse_args()
    for order in args.orders:
        assert 9 <= order <= 17
        verify(order, args.dir/f"m{order}.json")
