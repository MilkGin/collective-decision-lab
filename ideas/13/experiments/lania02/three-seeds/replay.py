"""Recheck the three-seed decoder against the repository's exact tree recursion.

Run python replay.py > /tmp/three-seeds.csv. No baseline files are written.
"""
import csv
import sys
from collections import Counter, defaultdict
from check import distances
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from study.decision13.exact import adjlist, cover, make  # noqa: E402

DATA = ROOT / "study/decision13"


def read(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def groups(rows):
    return np.unique(rows, axis=0, return_inverse=True)[1].ravel()


def summarize(G, S):
    n = len(G)
    A = np.zeros((n, n), dtype=np.int64)
    for v, row in enumerate(G):
        A[v, row] = 1
    deg = A.sum(axis=1)
    a = S @ A
    # Lexicographic encoding of (is seed, degree, adjacent seed count).
    base = groups(np.sort((S * n + deg) * 4 + a, axis=1))
    pairwise = np.array([distances(G, [v]) for v in range(n)])
    i, j, k = np.nonzero(S)[1].reshape(-1, 3).T
    d = np.sort(np.column_stack([pairwise[i, j], pairwise[i, k], pairwise[j, k]]), axis=1)
    U, W = (d == 3).sum(axis=1), (d == 4).sum(axis=1)
    assert np.all(d.sum(axis=1) % 2 == 0)
    assert np.all((U + W < 3) | (U % 2 == 0))
    # Short pair counts and U,W determine the correction whenever it is nonzero.
    assert np.array_equal((d == 1).sum(axis=1), (a * S).sum(axis=1) // 2)
    assert np.array_equal((d == 2).sum(axis=1), (a * (a - 1)).sum(axis=1) // 2)
    return base, deg, a, d, U, W


def decode(S, deg, a, d, U, W, h):
    # Expected count for p=h/4 times 4^6. No floating-point comparisons.
    direct = 4**3 - 4**(3 - a) * (4 - h)**a
    result = 3 * 4**6 + ((1 - S) * direct * (4**3 + (deg - a) * h * 4**2)).sum(axis=1)
    result -= 2 * h**3 * 4**3 * U + h**4 * 4**2 * W
    active = (d[:, 2] == 3) | (d[:, 2] == 4)
    length = d[active].sum(axis=1) // 2
    result[active] += (5 - d[active, 2]) * h**length * 4**(6 - length)
    return result


def widths(keys, counts):
    nkeys = int(keys.max()) + 1
    lo = np.full((nkeys, counts.shape[1]), np.iinfo(np.int64).max, dtype=np.int64)
    hi = np.zeros_like(lo)
    np.minimum.at(lo, keys, counts)
    np.maximum.at(hi, keys, counts)
    return (hi - lo)[keys]


def main():
    S, _ = make(30, 3)
    data = defaultdict(list)
    bits = defaultdict(Counter)
    seen = set()
    for row in read("trees.csv"):
        graph, family = int(row["graph"]), row["family"]
        assert graph not in seen
        seen.add(graph)
        G = adjlist(30, [tuple(map(int, e.split("-"))) for e in row["edges"].split()])
        base, deg, a, d, U, W = summarize(G, S)
        extra = groups(np.column_stack([base, U, W]))
        for h in (1, 2, 3):
            counts, den, _ = cover(G, S, h)
            assert den == 30 * 4**29
            expected = decode(S, deg, a, d, U, W, h) * 4**23
            assert np.array_equal(expected, counts[:, 1])
            pairs = np.unique(np.column_stack([base, counts[:, 1]]), axis=0)
            max_responses = int(np.bincount(pairs[:, 0]).max())
            assert max_responses <= 8
            bits[family, h][(max_responses - 1).bit_length()] += 1
            for name, code in (("one-hop", base), ("one-hop+UW", extra)):
                width = widths(code, counts)
                assert not width[:, 0].any()
                if name == "one-hop+UW":
                    assert not width[:, 1].any()
                for t in (2, 3, 4, 29, "all"):
                    w = width.max(axis=1) if t == "all" else width[:, t - 1]
                    # The half-width strictly exceeds 1% iff w > den/50.
                    data[family, h, str(t), name].append(
                        (int((w > den // 50).sum()), int(w.max()) / (2 * den))
                    )
    assert seen == set(range(60))
    comparisons = 0
    for row in read("sensitivity.csv"):
        if row["radius"] != "1":
            continue
        h = round(float(row["p"]) * 4)
        rows = data[row["family"], h, row["T"], "one-hop"]
        assert int(row["above_graphs"]) == sum(n > 0 for n, _ in rows)
        assert abs(float(row["average_share"]) - sum(n for n, _ in rows) / (30 * len(S))) < 1e-12
        assert abs(float(row["average_max"]) - sum(r for _, r in rows) / 30) < 1e-12
        comparisons += 1
    assert comparisons == 24
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["family", "p", "deadline", "summary", "layouts", "over_1pp",
                     "share_pct", "mean_max_regret_pp"])
    for (family, h, t, name), rows in sorted(data.items()):
        assert len(rows) == 30
        total = len(rows) * len(S)
        over = sum(n for n, _ in rows)
        writer.writerow([family, h / 4, t, name, total, over, f"{100 * over / total:.6f}",
                         f"{100 * sum(r for _, r in rows) / len(rows):.6f}"])
    print("Matched 24 baseline rows and 730800 decoder values.", file=sys.stderr)
    for (family, h), cnt in sorted(bits.items()):
        print(f"{family} p={h/4} exact two-round extra bits, tree counts {dict(sorted(cnt.items()))}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
