"""Condition on seeded pendant edges, then check the comb residual argument.

All intermediate expected counts are scaled to integers. The independent
whole-tree reference uses inclusion-exclusion in comb_check.py.
"""
from fractions import Fraction
from itertools import pairwise
import json

if __package__:
    from .comb_check import direct_half, histogram, increments, subsets
else:
    from comb_check import direct_half, histogram, increments, subsets


def conditioned(n, spine, leaves, a, b):
    """Calculate count increments for p=a/b. Track the omitted parent correction."""
    # Probabilities p^d in a spine interval, scaled by b^(n-1).
    power = [a**d * b**(n-1-d) for d in range(n)]
    denominator = b**(n + len(leaves))
    raw = [0] * (n+2)
    raw[0] = len(leaves) * denominator
    remove = [0] * (n+2)
    edge_load = [0] * (n-1)
    site_load = [0] * n
    for opened in subsets(leaves):
        weight = a**len(opened) * (b-a)**(len(leaves)-len(opened))
        beacons = {s: 1 for s in opened}
        beacons.update({s: 0 for s in spine})
        full = [0] * (n+1)
        marked = [0] * (n+1)

        def arrival(x, t, mass):
            full[t] += mass
            if x in leaves:
                marked[t] += mass

        for x, t in beacons.items():
            arrival(x, t, power[0])
        for left, right in pairwise([-1, *sorted(beacons), n]):
            interior = range(left+1, right)
            failed = sum(x in leaves for x in interior)
            for e in range(max(left, 0), min(right, n-1)):
                edge_load[e] += weight * failed
            for x in interior:
                site_load[x] += weight * failed
                if left >= 0:
                    t_left = x-left + beacons[left]
                    arrival(x, t_left, power[x-left])
                if right < n:
                    t_right = right-x + beacons[right]
                    arrival(x, t_right, power[right-x])
                if left >= 0 and right < n:
                    # Both routes work. Subtract their intersection once.
                    arrival(x, max(t_left, t_right), -power[right-left])
        for t, mass in enumerate(full):
            raw[t] += b * weight * mass
            raw[t+1] += a * weight * mass
            remove[t+1] += a * weight * marked[t]

    actual = [x-y for x, y in zip(raw, remove)]
    bound = Fraction(2*(b-a), a)
    for loads in (edge_load, site_load):
        assert all(x <= bound * b**len(leaves) for x in loads)
        assert sum(loads) <= n * bound * b**len(leaves)
    return actual, raw, denominator, [Fraction(x, b**len(leaves)) for x in site_load]


def exhaustive(a, b):
    layouts = states = 0
    max_site = max_rate = Fraction(0)
    for n in range(1, 6):
        weights = [a**d * b**(2*n-1-d) for d in range(2*n)]
        for spine in subsets(range(n)):
            for leaves in subsets(range(n)):
                layouts += 1
                states += 1 << len(leaves)
                actual, _, den, loads = conditioned(n, spine, leaves, a, b)
                poly = increments(n, spine, leaves)
                for count, row in zip(actual, poly, strict=True):
                    ref = sum(c*weights[d] for d, c in row.items())
                    assert count * b**(2*n-1) == den * ref
                max_site = max([max_site, *loads])
                max_rate = max(max_rate, sum(loads, Fraction(0)) / n)
    return dict(p=str(Fraction(a, b)), layouts=layouts, conditioned_states=states,
                max_expected_site_load=str(max_site), max_expected_site_load_sum_over_n=str(max_rate))


def omitted_correction():
    # Identical radius-one histograms. Omitting the parent term reverses
    # which layout has greater coverage at t=4.
    n, a, b = 6, (0, 1, 4), (0, 2, 3)
    assert histogram(n, (), a, 1) == histogram(n, (), b, 1)
    values = []
    for leaves in (a, b):
        counts, raw, den, _ = conditioned(n, (), leaves, 1, 2)
        values.append([Fraction(sum(v[:5]), 2*n*den) for v in (counts, raw)])
        bfs = direct_half(n, (), leaves)
        assert values[-1][0] == Fraction(sum(bfs[:5]), 2*n*2**(2*n-1))
    assert values == [[Fraction(539, 1024), Fraction(1841, 3072)],
                      [Fraction(269, 512), Fraction(463, 768)]]
    assert values[0][0] > values[1][0] and values[0][1] < values[1][1]
    return dict(n=n, leaves=[list(a), list(b)], p="1/2", t=4,
                correct=[str(x) for x, _ in values], uncorrected=[str(y) for _, y in values])


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    return dict(n1_to_5=[exhaustive(a, b) for a, b in [(1, 3), (1, 2), (4, 5)]],
                same_histogram=omitted_correction())


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
