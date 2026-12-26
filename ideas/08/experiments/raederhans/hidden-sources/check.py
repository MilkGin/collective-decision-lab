"""Direct ordered-data checks. Standard library only, Python 3.10+.

No prior over block sizes is assumed in the problem. A prior mixture below
certifies a lower bound, and its count rule gives a matching upper bound.
"""
from csv import DictReader
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path


def baseline(path=None):
    if path is None:
        path = Path(__file__).resolve().parents[5] / "screening/08.csv"
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f))
    assert len(rows) == 12
    for row in rows:
        a, b, copies = (int(row[k]) for k in ("voteA", "voteB", "copiesA"))
        for key, weight in [("dedup", 1), ("text", copies)]:
            margin = (2*a - 1)*weight + (2*b - 1)
            assert abs(float(row[key]) - 1/(1 + F(3, 7)**margin)) < 1e-14
    print("Original 08 table: all 12 posterior pairs match.")


def partitions(n, m, blocks=(), i=0):
    # Unlabelled nonempty blocks as disjoint bit masks in discovery order.
    if i == n:
        if len(blocks) == m:
            yield blocks
        return
    if len(blocks) + n - i < m:
        return
    bit = 1 << i
    for j in range(len(blocks)):
        yield from partitions(n, m, blocks[:j]+(blocks[j]+bit,)+blocks[j+1:], i+1)
    if len(blocks) < m:
        yield from partitions(n, m, blocks+(bit,), i+1)


def table(blocks, n, den):
    # Each outcome: state, original binary vector, independent flip mask.
    # Joint table omits the prior 1/2. Flip probability is 1/den or 0.
    m = len(blocks)
    rows = [[0] * (1 << n) for _ in range(2)]
    flip = [(v, (den - 1)**(n - v.bit_count())) for v in range(1 << n)] if den else [(0, 1)]
    for bits in product(range(2), repeat=m):
        base = sum(b for b, x in zip(blocks, bits) if x)
        ones = sum(bits)
        a, b = 7**(m-ones) * 3**ones, 7**ones * 3**(m-ones)
        for mask, mass in flip:
            rows[0][base ^ mask] += mass * a
            rows[1][base ^ mask] += mass * b
    return rows


def count_check(shape, den, row):
    # Independent route: combine original source signals, then pass their
    # count through the two-binomial reporting channel.
    n = sum(shape)
    raw = [1]
    for size in shape:
        nxt = [0] * (len(raw) + size)
        for k, mass in enumerate(raw):
            nxt[k] += 3 * mass
            nxt[k+size] += 7 * mass
        raw = nxt
    if not den:
        assert row == raw
        return
    out = [0] * (n+1)
    for w, mass in enumerate(raw):
        for i in range(w+1):
            for j in range(n-w+1):
                out[i+j] += mass * comb(w, i)*comb(n-w, j)*(den-1)**(i+n-w-j)
    assert out == row


def game(m, den):
    n = m + 2
    unit = 10**m * (den or 1)**n
    records, mixed = {}, {}
    count = 0
    for blocks in partitions(n, m):
        count += 1
        shape = tuple(sorted((b.bit_count() for b in blocks), reverse=True))
        rows = table(blocks, n, den)
        assert all(sum(row) == unit for row in rows)
        aggregate = mixed.setdefault(shape, [[0] * (1 << n) for _ in range(2)])
        law = [0] * (n+1)
        for mask, mass in enumerate(rows[1]):
            law[mask.bit_count()] += mass
            assert mass == rows[0][((1 << n)-1) ^ mask]
            for state in (0, 1):
                aggregate[state][mask] += rows[state][mask]
        full = sum(F(a*b, a+b) for a, b in zip(*rows) if a+b) / (2*unit)
        assert records.setdefault(shape, (law, full)) == (law, full)
    assert count == {3: 25, 5: 140}[m] and len(records) == 2
    for shape, (law, _) in records.items():
        count_check(shape, den, law)
        # Under random placement, every ordered vector has a likelihood
        # depending only on its count, even after independent flips.
        for state, row in enumerate(mixed[shape]):
            totals = {}
            for mask, mass in enumerate(row):
                k = mask.bit_count()
                assert totals.setdefault(k, mass) == mass

    (a, oa), (b, ob) = [records[key] for key in sorted(records, reverse=True)]
    def evaluate(w):
        c = [w*x + (1-w)*y for x, y in zip(a, b)]
        f = [F(x, x+y) if x+y else F(1, 2) for x, y in zip(c, reversed(c))]
        def regret(law, oracle):
            return sum(x*(1-y)**2 for x, y in zip(law, f))/unit - oracle
        return regret(a, oa), regret(b, ob), f
    # Concavity gives monotone regret difference. The oracle term for
    # each shape is subtracted separately, in particular when den > 0.
    left, right = F(0), F(1)
    for _ in range(60):
        w = (left+right)/2
        x, y, _ = evaluate(w)
        if x > y:
            left = w
        else:
            right = w
    if evaluate(F(1))[0] >= evaluate(F(1))[1]:
        w = F(1)
    elif evaluate(F(0))[0] <= evaluate(F(0))[1]:
        w = F(0)
    x, y, f = evaluate(w)
    low, high = w*x+(1-w)*y, max(x, y)
    sizes = max(evaluate(F(0))[1], evaluate(F(1))[0])
    assert 0 <= sizes <= high and 0 <= high-low < F(1, 10**15)
    # Proposition 1. Compute posterior disagreement from unconditional
    # count masses, separately from the state-one loss in evaluate().
    ba, _, pa = evaluate(F(1))
    _, bb, pb = evaluate(F(0))
    for weight in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1), w):
        ra, rb, _ = evaluate(weight)
        disagreement = F(0)
        for k in range(n+1):
            ua = weight * (a[k]+a[n-k]) / (2*unit)
            ub = (1-weight) * (b[k]+b[n-k]) / (2*unit)
            if ua+ub:
                disagreement += ua*ub / (ua+ub) * (pa[k]-pb[k])**2
        cost = weight*(sizes-ba) + (1-weight)*(sizes-bb)
        value = weight*ra + (1-weight)*rb
        assert value-sizes == disagreement-cost
        if weight == F(1, 2) and not den:
            assert disagreement > 0
            assert (disagreement > cost) == (m == 3)
        if weight == w:
            assert 0 <= high-sizes-(disagreement-cost) < F(1, 10**15)
    if not den and m == 5:
        assert (pa[2], pb[2]) == (F(3, 10), F(243, 1370))
        assert f[3:5] == [F(123, 242), F(119, 242)]
        assert low == high == sizes == F(1483524, 69953125)
    if not den and m == 3:
        assert sizes == 0 and F(115296, 10**7) < low < F(115297, 10**7)
    print(f"m={m}, flips={F(1, den) if den else 0}, {count} partitions, "
          f"sizes={float(sizes):.10f}, hidden={float(low):.10f}, "
          f"triple prior={float(w):.8f}, center step={float(f[n//2+1]-f[n//2]):.8f}")


def shapes(total, cap=None):
    if not total:
        yield ()
        return
    for j in range(min(total, cap or total), 0, -1):
        for tail in shapes(total-j, j):
            yield (j,)+tail


def monotone():
    # Directly convolve mixed original counts, then replace each raw
    # count by its independent-noise count law. No odds formula is used.
    total = 0
    minors = 0
    for m in range(6, 27):
        n = m + 2
        rows = []
        for w in range(n+1):
            row = [0] * (n+1)
            for i in range(w+1):
                for j in range(n-w+1):
                    row[i+j] += comb(w, i) * comb(n-w, j) * 7**(i+n-w-j)
            assert sum(row) == 8**n
            if rows:
                prev = rows[-1]
                for k in range(n):
                    assert prev[k]*row[k+1] > row[k]*prev[k+1]
                    minors += 1
            rows.append(row)
        for correct, wrong in [(501, 499), (7, 3), (31, 1)]:
            laws = []
            for sizes in [(3,) + (1,)*(m-1), (2, 2) + (1,)*(m-2)]:
                law = [1]
                for size in sizes:
                    nxt = [0] * (len(law)+size)
                    for k, p in enumerate(law):
                        nxt[k] += p*wrong
                        nxt[k+size] += p*correct
                    law = nxt
                laws.append(law)
            for j in range(11):
                mixed = [j*a+(10-j)*b for a, b in zip(*laws)]
                noisy = [sum(u*v for u, v in zip(mixed, col)) for col in zip(*rows)]
                for pmf in (mixed, noisy):
                    for k in range(n):
                        assert pmf[k+1]*pmf[n-k] > pmf[k]*pmf[n-k-1]
                        total += 1
    print(f"Ordered posterior: {total} adjacent comparisons and {minors} channel minors passed.")


def bands():
    # Delta = 1/50. Test the F/M intersection bound and the stronger
    # size-informed H bound for every positive-extra shape up to total 26.
    checked = 0
    for e in range(1, 27):
        for parts in shapes(e):
            law = [1]
            for size in parts:
                nxt = [0] * (len(law)+size)
                for k, p in enumerate(law):
                    nxt[k] += 3*p
                    nxt[k+size] += 7*p
                law = nxt
            total = 10**len(parts)
            h = sum(p for k, p in enumerate(law) if 25*k <= e)
            f = sum(p for k, p in enumerate(law) if 25*k < 12*e)
            mid = sum(p for k, p in enumerate(law) if 12*e <= 25*k <= 13*e)
            if 25*parts[0] > e:
                assert 5*(2*f+mid) <= 3*total
                if 25*parts[0] <= 13*e:
                    assert 100*h <= 9*total
                else:
                    assert mid == 0
            else:
                assert 10*(f+mid) <= 3*total
            checked += 1
    print(f"Second transition: {checked} integer partitions of 1..26 extra copies checked.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Path to the supplied 12-row 08.csv")
    baseline(parser.parse_args().baseline)
    for source_count in (3, 5):
        for flip_denominator in (0, 8):
            game(source_count, flip_denominator)
    print("Disclosure identity: five grid priors and the optimized prior in each of four games.")
    bands()
    monotone()
