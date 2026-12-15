"""An independent check of the shifted comb construction over Z[p].

A polynomial is a Counter from exponent to signed integer coefficient.
No imports from the message-passing implementation in ../code.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb


def add_term(poly, scale, p_power, failure_power):
    """Accumulate scale * p**p_power * (1-p)**failure_power."""
    for e in range(failure_power + 1):
        poly[p_power + e] += scale * (-1)**e * comb(failure_power, e)


def evaluate(poly, p):
    return sum((k * p**j for j, k in poly.items() if k), Fraction(0))


def increment(length, marks, t):
    """New arrivals at step t by inclusion-exclusion on the unique paths.

    The spine endpoints 0 and length are seeds. Each mark is a seeded leaf.
    Sources are (anchor, is_leaf). The probability of opening a union of
    paths to the same target is p raised to its span plus pendant edges.
    """
    seeds = {(0, 0), (length, 0)} | {(z, 1) for z in marks}
    assert len(seeds) == len(marks) + 2
    answer = Counter()
    # Only these targets admit an arrival exactly at t. Count each once,
    # including coincidences of distances from different seeds.
    targets = set()
    for z, a in seeds:
        for leaf in (0, 1):
            step = t - a - leaf
            if step >= 0:
                for v in (z - step, z + step):
                    if 0 <= v <= length:
                        targets.add((v, leaf))
    for v, leaf in targets - seeds:
        near = []
        for z, a in seeds:
            d = abs(z - v) + a + leaf
            if d <= t:
                near.append((z, a, d))
        for size in range(1, len(near) + 1):
            for subset in combinations(near, size):
                # Terms already present at time t-1 disappear in the difference.
                if max(y[2] for y in subset) != t:
                    continue
                anchors = [v] + [y[0] for y in subset]
                span = max(anchors) - min(anchors)
                edges = span + leaf + sum(y[1] for y in subset)
                answer[edges] += 1 if size % 2 else -1
    return answer


def by_components(length, marks):
    """Second computation for tiny rows. Enumerate every open component."""
    n = length + 1
    seeds = {0, length} | {n + v for v in marks}
    edges = [(v, v + 1) for v in range(length)] + [(v, n + v) for v in range(n)]
    histogram = Counter()
    for mask in range(1 << len(edges)):
        adj = [[] for _ in range(2*n)]
        for k, (v, w) in enumerate(edges):
            if (mask >> k) & 1:
                adj[v].append(w)
                adj[w].append(v)
        reached, front = set(seeds), set(seeds)
        t = 0
        while front:
            front = {w for v in front for w in adj[v]} - reached
            reached |= front
            t += 1
            if front:
                histogram[t, mask.bit_count()] += len(front)
    result = [Counter() for _ in range(2*n)]
    for (t, opened), total in histogram.items():
        add_term(result[t], total, opened, len(edges) - opened)
    return result


def small_checks():
    count = 0
    for length in range(2, 6):
        for bits in product((0, 1), repeat=length-1):
            marks = {j+1 for j, x in enumerate(bits) if x}
            data = by_components(length, marks)
            for t in range(1, len(data)):
                assert increment(length, marks, t) == data[t]
                count += 1
    return count


def positions(g, h, b, m, w):
    u = 2**h
    assert g*h <= 2*m and b*u <= m
    labels = [[w*((2*(g-1-a)+1)*h-l) for l in range(h)] for a in range(g)]
    columns = [5*w*m+w*(c+1) for c in range(b*u)]
    return 20*w*m, labels, columns


def bit(j, l):
    return (j >> l) & 1


def row(length, labels, j, occupied, e, i):
    z = [x + bit(j, l) + e for l, x in enumerate(labels)]
    return increment(length, z + list(occupied), length-i+1)


def shifted_prediction(length, labels, b, marked, j):
    # Single-row identity (8) in supplement.tex. No matched-prefix condition.
    out = Counter()
    for l, x in enumerate(labels):
        d = length - x - bit(j, l)
        add_term(out, -2, d, b+l+1)
        add_term(out, -(2-int(marked)), d+1, b+l+1)
    return out


def row_tests():
    # Explore all row histories, including histories with multiple earlier
    # disagreements. Distinct rows may be checked separately by linearity.
    cases = 0
    for g, h, b, m, w in [(2, 1, 3, 6, 6), (2, 2, 2, 8, 6), (1, 3, 1, 8, 9)]:
        length, blocks, columns = positions(g, h, b, m, w)
        u = 2**h
        for labels in blocks:
            for j in range(u):
                batches = [columns[k:k+u] for k in range(0, len(columns), u)]
                for picks in product(*batches):
                    for i in columns:
                        measured = row(length, labels, j, picks, 1, i)
                        measured.subtract(row(length, labels, j, picks, 0, i))
                        assert measured == shifted_prediction(length, labels, b, i in picks, j)
                        cases += 1
    return cases


def shifted_arrays():
    # Exact column-by-column identity against one reference array. Subtracting
    # two reference identities implies the equality for every pair, even when
    # earlier assignments differ and the present assignments coincide.
    cases = pairs = zeros = late = 0
    for g, h, b, m in [(1, 1, 3, 6), (2, 1, 2, 4), (1, 2, 1, 4),
                        (3, 1, 2, 4), (2, 2, 1, 4)]:
        length, blocks, columns = positions(g, h, b, m, 6)
        u = 2**h
        words = [sum(x, ()) for x in product(permutations(range(u)), repeat=b)]
        table = {}
        for a, labels in enumerate(blocks):
            for word in words:
                for c, i in enumerate(columns):
                    delta = Counter()
                    for j in range(u):
                        occupied = [pos for pos, slot in zip(columns, word) if j == slot]
                        delta.update(row(length, labels, j, occupied, 1, i))
                        delta.subtract(row(length, labels, j, occupied, 0, i))
                    table[a, word, c] = delta
        count = 0
        for state in product(words, repeat=g):
            count += 1
            differs = False
            for c in range(len(columns)):
                got, want = Counter(), Counter()
                for a, word in enumerate(state):
                    got.update(table[a, word, c])
                    got.subtract(table[a, words[0], c])
                    for l, x in enumerate(blocks[a]):
                        digit = bit(word[c], l) - bit(words[0][c], l)
                        add_term(want, digit, length - x, b + l + 2)
                assert got == want
                same = all(word[c] == words[0][c] for word in state)
                assert same == (not any(got.values()))
                late += differs
                zeros += differs and same
                differs |= not same
                cases += 1
        pairs += comb(count, 2) * len(columns)
    return dict(reference_columns=cases, implied_pair_columns=pairs,
                after_earlier_difference=late, same_after_difference=zeros)


def cancellation():
    """A valid example where the version-zero first differing increment ties."""
    g, h, b, m, w = 17, 2, 2, 17, 6
    length, blocks, columns = positions(g, h, b, m, w)
    i = columns[4]
    measured = [Counter(), Counter()]
    predicted = Counter()
    for a, labels in enumerate(blocks):
        first = (2, 3, 0, 1) if not a else (2, 1, 0, 3)
        for sign, second in ((1, (1, 0, 2, 3)), (-1, (0, 1, 2, 3))):
            word = first + second
            for j in range(4):
                occupied = [pos for pos, slot in zip(columns, word) if j == slot]
                for e in (0, 1):
                    term = row(length, labels, j, occupied, e, i)
                    if sign == 1:
                        measured[e].update(term)
                    else:
                        measured[e].subtract(term)
        add_term(predicted, 1, length - labels[0], b+2)
    polynomial = Counter()
    for k, factor in [(0,1), (6,-17), (12,16)]:
        add_term(polynomial, factor, 1508+k, 1)
    for a in range(17):
        add_term(polynomial, 1, 1508+137+24*a, 3)
    assert polynomial == measured[0]
    actual = measured[1].copy()
    actual.subtract(measured[0])
    assert actual == predicted
    low, high = Fraction(3, 5), Fraction(13, 20)
    assert high**w <= (1-high)/4
    assert evaluate(measured[0], low) > 0 > evaluate(measured[0], high)
    # Factor out p**k before bisection to keep the certificate compact.
    k = min(j for j, value in measured[0].items() if value)
    reduced = {j-k: v for j, v in measured[0].items() if v}
    for _ in range(24):
        mid = (low + high)/2
        if evaluate(reduced, mid) > 0:
            low = mid
        else:
            high = mid
    assert evaluate(reduced, low) > 0 > evaluate(reduced, high)
    return dict(R=length, i=i, t=length-i+1, n=1+g*2**h*length,
                p_interval=[str(low), str(high)], common_power=k,
                reduced_polynomial={str(e): v for e, v in sorted(reduced.items())})


def run():
    return dict(component_increments=small_checks(), row_polynomials=row_tests(),
                arrays=shifted_arrays(), cancellation=cancellation())


if __name__ == "__main__":
    print(run())
