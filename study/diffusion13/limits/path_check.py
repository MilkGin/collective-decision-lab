"""Rational checks of the gap columns, partition counts and joint symbol reads."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
import json


def gap_columns():
    samples = 0
    max_variation = 0
    for p in (F(1, 5), F(1, 2), F(4, 5)):
        powers = [p**i for i in range(72)]
        for length in range(1, 35):
            previous = last = variation = 0
            for t in range(1, 2*length+4):
                # Compute expected coverage site by site from two disjoint routes.
                total = 0
                for x in range(1, length):
                    left = powers[x] if x <= t else 0
                    right = powers[length-x] if length-x <= t else 0
                    total += 1-(1-left)*(1-right)
                column = (total-previous-2*powers[t])/powers[length]
                expected = -2*powers[t-length] if t >= length else 0
                expected -= sum(max(x, length-x) == t for x in range(1, length))
                assert column == expected
                variation += abs(column-last)
                previous, last = total, column
                samples += 1
            # The remaining tail is monotone and converges to zero.
            variation += abs(last)
            assert variation == 4
            max_variation = max(max_variation, variation)
    return dict(samples=samples, max_variation=str(max_variation))


def partitions(limit=55):
    # count[j][n] counts partitions of all sums <= n with largest part <= j.
    count = [[1]*(limit+1)]
    cases = 0
    for j in range(1, limit+1):
        row = count[-1].copy()
        for n in range(j, limit+1):
            row[n] += row[n-j]
        count.append(row)
        for n in range(j, limit+1):
            counts = [count[j-1][n-i*j] for i in range(n//j+1)]
            assert sum(counts) == row[n]
            assert all(x >= y for x, y in zip(counts, counts[1:]))
            moment = sum(i*m for i, m in enumerate(counts))
            assert j*(j+1)*moment <= 2*n*row[n]
            # At least half the mass is below twice the mean upper bound.
            initial = 1+4*n//(j*(j+1))
            assert 2*sum(counts[:initial]) >= row[n]
            assert 2*initial*count[j-1][n] >= row[n]
            cases += 1
    return dict(limit=limit, cases=cases)


def row_increment(length, marks, p, t):
    """Condition on open marked pendants, without using the column identity."""
    assert t >= 3
    powers = [p**i for i in range(length+1)]
    total = F(0)
    for bits in product((0, 1), repeat=len(marks)):
        active = [x for x, bit in zip(marks, bits) if bit]
        weight = p**len(active)*(1-p)**(len(marks)-len(active))
        sources = [0, *active, length]
        # Sources and their leaves have no new arrivals this late.
        for left, right in zip(sources, sources[1:]):
            for x in range(left+1, right):
                a, b = x-left, right-x
                ta, tb = a+(left > 0), b+(right < length)

                def new(step):
                    return (powers[a]*(ta == step)+powers[b]*(tb == step)
                            - powers[a+b]*(max(ta, tb) == step))

                total += weight*(new(t)+(0 if x in marks else p*new(t-1)))
    return total


def joint_reads(p):
    # Two groups of two rows, one fair label per row, two permutation batches.
    w = 2
    while p**w > (1-p)/4:
        w += 1
    first = 4*w+2
    length = 2*(first+3)+4
    spacing = F(2, 3)*(1-p)**3*p**(length+1)
    masks = tuple(product((0, 1), repeat=4))

    @lru_cache(None)
    def score(group, label, x, y, t):
        marks = (w*(2*group+1)+label, first+x, first+2+y)
        return row_increment(length, marks, p, t)

    alternatives = comparisons = suffix_checks = windows = near = 0
    # In each two-column batch the first column determines the second.
    for column in (0, 2):
        t = length-(first+column)+1
        scores = {}
        for data in masks:
            key = tuple(tuple(data[2*g+j//2] ^ (j % 2) for g in range(2))
                        for j in range(column+1))
            values = [sum(score(g, labels[2*g+r], data[2*g] ^ r, data[2*g+1] ^ r, t)
                          for g in range(2) for r in range(2)) for labels in masks]
            if key in scores:
                assert scores[key] == values
                suffix_checks += len(values)
            scores[key] = values
        for x, y in combinations(scores, 2):
            if x[:-1] != y[:-1]:
                continue
            changed = sum(i != j for i, j in zip(x[-1], y[-1]))
            assert 1 <= changed <= 2
            gaps = [a-b for a, b in zip(scores[x], scores[y])]
            assert max(map(abs, gaps)) <= changed*p**t
            # Test all translations of the tolerance interval. An extra hit
            # would span at least one block of 1+allowed sorted differences.
            gaps.sort()
            allowed = len(masks) // 2**changed
            assert all(2*(b-a) > spacing for a, b in zip(gaps, gaps[allowed:]))
            windows += 1
            for d in range(-3, 4):
                # H_t = 1. Test each signed partition offset separately.
                offset = 2*d*(1-p)*p**t
                hits = sum(4*abs(diff+offset) <= spacing for diff in gaps)
                assert hits*2**changed <= len(masks)
                alternatives += 1
                comparisons += len(masks)
                near += hits
    assert alternatives and suffix_checks
    return dict(p=str(p), edges=length, designs=len(masks), alternatives=alternatives,
                comparisons=comparisons, suffix_checks=suffix_checks,
                all_translations=windows, near=near)


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    return dict(columns=gap_columns(), partitions=partitions(),
                joint=[joint_reads(p) for p in (F(1, 2), F(2, 3), F(1, 3))])


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
