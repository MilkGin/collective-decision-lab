"""Route blocks and the conjugate filter, with exact polynomial tests."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frontiers"))
from comb_check import increments  # noqa: E402


def intervals(word, defect):
    """Enumerate endpoint pairs by blocks, including empty interiors."""
    n = len(word)
    sites = [-1]+[i for i, w in enumerate(word) if w in ("S", defect)]+[n]
    seen = set()
    for h in range(len(sites)-1):
        length = 0
        for j in range(len(sites)-h-1):
            inside = sites[j+1:j+h+1]
            if any(word[i] == "S" for i in inside):
                continue
            lo, hi = sites[j], sites[j+h+1]
            length += hi-lo
            for x in range(max(lo, 0), sites[j+1]):
                for y in range(max(x, sites[j+h])+1, min(hi+1, n)):
                    assert (x, y) not in seen
                    seen.add((x, y))
                    yield x, y, inside
        assert length <= (h+1)*(n+1)
    assert seen == {(i, j) for i in range(n) for j in range(i+1, n)
                    if "S" not in word[i+1:j]}


def add(row, power, closed, weight):
    """Add weight times X^power (1-X)^closed."""
    for j in range(closed+1):
        row[power+j] += weight*(-1)**j*comb(closed, j)


def clean(row):
    return Counter({i: c for i, c in row.items() if c})


def routes(layout, defect):
    # B denotes a seeded spine vertex with a seeded leaf.
    word = layout.replace("B", "S")
    rows = [Counter() for _ in range(len(word)+2)]
    add(rows[0], 0, 0, len(word)-word.count("N")+layout.count("B"))
    add(rows[1], 1, 0, layout.count("S")+layout.count("M"))
    for x, y, inside in intervals(word, defect):
        s = y-x
        marks = len(inside) if defect == "M" else s-1-len(inside)
        for source, target in ((word[x], word[y]), (word[y], word[x])):
            if source != "N" and target != "S":
                t = s+(source == "M")
                add(rows[t], t, marks+(target == "M"), 1)
                if target == "N":
                    add(rows[t+1], t+1, marks, 1)
        if word[x] == "N" or word[y] == "N" or s < 2:
            continue
        u, v = int(word[x] == "M"), int(word[y] == "M")
        centers = Counter(max(i-x+u, y-i+v) for i in inside)
        previous = 0
        for t in range(1, s+1):
            total = (s-1-max(0, s-1-t+u)-max(0, s-1-t+v)
                     +max(0, s-1-2*t+u+v))
            count = total-previous
            previous = total
            ordinary = count-centers[t]
            assert ordinary >= 0
            leaves = ordinary if defect == "M" else centers[t]
            add(rows[t], s+u+v, marks, -count)
            add(rows[t+1], s+u+v+1, marks, -leaves)
        assert previous == s-1
    return tuple(map(clean, rows))


def filtered(rows):
    # Apply Q_X/(1-D) to the already differenced sequence.
    for power, closed in [(0, 0)]+[(1, 0), (2, 0), (1, 1), (2, 2)]*2:
        out = [Counter(row) for row in rows]+[Counter()]
        for t, row in enumerate(rows):
            for j, c in row.items():
                add(out[t+1], j+power, closed, -c)
        rows = list(map(clean, out))
    assert all(t-1 <= j <= 4*t for t, row in enumerate(rows) for j in row)
    return len(rows)-1


def breaks():
    """Direct geometric products are annihilated away from their breaks."""
    cases = 0
    for b, (u, w), (v, y) in product((Fraction(1, 2), -1, -2),
                                      [(1, 1), (1, 12), (7, 26)],
                                      [(1, 5), (4, 20), (30, 36)]):
        seq = [sum(b**i for i in range(u, min(t, w)+1)) *
               sum(b**j for j in range(v, min(t, y)+1)) for t in range(48)]
        for c in (1, b, b*b):
            seq = [seq[0]]+[a-c*prev for prev, a in zip(seq, seq[1:])]
        assert all(not val or any(0 <= t-k < 3 for k in (u, w+1, v, y+1))
                   for t, val in enumerate(seq))
        cases += 1
    return cases


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    layouts = coordinates = 0
    for n in range(1, 7):
        alphabet = "NSMB" if n <= 5 else "NSM"
        for chars in product(alphabet, repeat=n):
            word = "".join(chars)
            ref = increments(n, tuple(i for i, c in enumerate(word) if c in "SB"),
                             tuple(i for i, c in enumerate(word) if c in "MB"))
            assert routes(word, "M") == routes(word, "N") == ref
            coordinates += filtered(ref)
            layouts += 1
    return dict(layouts=layouts, block_decompositions=2*layouts,
                filtered_coordinates=coordinates, geometric_products=breaks())


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
