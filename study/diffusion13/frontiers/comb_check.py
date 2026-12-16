"""Check the two sparse comb codes over Z[p], using zero-based spine coordinates.

The enumerator uses inclusion-exclusion of whole tree paths. It does not split
a layout into gaps, use tail decoding, or assume independent arrivals.
"""
from collections import Counter
from fractions import Fraction
from itertools import accumulate, combinations, combinations_with_replacement
from math import comb
import json


def subsets(items):
    for k in range(len(items) + 1):
        yield from combinations(items, k)


def increments(n, spine, leaves):
    """Expected counts first reached at t, indexed by (t, power of p)."""
    seeds = [(x, 0) for x in spine] + [(x, 1) for x in leaves]
    targets = [(x, b) for x in range(n) for b in (0, 1) if (x, b) not in seeds]
    counts = [[0] * (2*n) for _ in range(n+2)]
    counts[0][0] = len(seeds)
    for sources in subsets(seeds):
        if not sources:
            continue
        left, right = min(sources)[0], max(sources)[0]
        end_r = max(x+b for x, b in sources)
        end_l = min(x-b for x, b in sources)
        pendants = sum(b for _, b in sources)
        sign = 1 if len(sources) % 2 else -1
        for x, b in targets:
            # Intersection first included at the longest required distance.
            # Shared edges count just once, even if there are tied paths.
            t = b + max(end_r-x, x-end_l)
            edges = max(x, right) - min(x, left) + pendants + b
            counts[t][edges] += sign
    return tuple(Counter({j: c for j, c in enumerate(row) if c}) for row in counts)


def histogram(n, spine, leaves, r):
    """Rooted marked induced balls in the underlying tree, without boundary degrees."""
    adj = [[] for _ in range(2*n)]
    for x in range(n):
        adj[x].append(x+n)
        adj[x+n].append(x)
        if x:
            adj[x].append(x-1)
            adj[x-1].append(x)
    marks = set(spine) | {n+x for x in leaves}

    def visit(v, parent, depth):
        children = (visit(u, v, depth-1) for u in adj[v] if u != parent)
        return (v in marks, tuple(sorted(children)) if depth else ())

    return Counter(visit(v, -1, r) for v in range(2*n))


def canonical(spine, leaves):
    """Sort the internal gaps, transporting their entire interior leaf masks."""
    if len(spine) < 2:
        return spine, leaves
    blocks = [(b-a, tuple(x-a for x in leaves if a < x < b))
              for a, b in zip(spine, spine[1:])]
    new_spine = [spine[0]]
    new_leaves = [x for x in leaves if x < spine[0] or x > spine[-1]]
    for length, offsets in sorted(blocks):
        new_leaves.extend(new_spine[-1] + x for x in offsets)
        new_spine.append(new_spine[-1] + length)
    new_leaves.extend(y for x, y in zip(spine, new_spine) if x in leaves)
    return tuple(new_spine), tuple(sorted(new_leaves))


def direct_half(n, spine, leaves):
    """Independent BFS over all open edge sets, p = 1/2. Return raw counts."""
    edges = [(x, x+1) for x in range(n-1)] + [(x, n+x) for x in range(n)]
    seeds = set(spine) | {n+x for x in leaves}
    counts = [0] * (n+2)
    for opened in subsets(edges):
        seen = seeds.copy()
        t = 0
        counts[0] += len(seen)
        while True:
            new = {v for u, v in opened if u in seen} | {u for u, v in opened if v in seen}
            new -= seen
            if not new:
                break
            t += 1
            counts[t] += len(new)
            seen |= new
    poly = increments(n, spine, leaves)
    assert counts == [sum(c << (len(edges)-j) for j, c in row.items()) for row in poly]
    return counts


def upper():
    total = changed = shifted = direct_states = 0
    for n in range(1, 7):
        for spine in subsets(range(n)):
            for leaves in subsets(range(n)):
                total += 1
                if n <= 4:
                    direct_half(n, spine, leaves)
                    direct_states += 1 << (2*n-1)
                s, l = canonical(spine, leaves)
                assert len(l) == len(leaves) and len(set(l)) == len(l)
                assert canonical(s, l) == (s, l)
                if (s, l) != (spine, leaves):
                    changed += 1
                    shifted += leaves != l
                    assert increments(n, spine, leaves) == increments(n, s, l)
    assert shifted > 0
    return dict(layouts_n1_to_6=total, changed_layouts=changed,
                changed_leaf_masks=shifted, bfs_layout_states_n1_to_4=direct_states)


def counterexample():
    # Sorting the spine gaps but leaving the leaf at absolute site 1 fails.
    n, a, b, leaves = 8, (0, 4, 7), (0, 3, 7), (1,)
    assert histogram(n, a, leaves, 1) == histogram(n, b, leaves, 1)
    s, l = canonical(a, leaves)
    assert (s, l) == (b, (4,))
    assert increments(n, a, leaves) == increments(n, s, l)
    values = [Fraction(sum(direct_half(n, layout, leaves)[:3]), 2*n * 2**(2*n-1))
              for layout in (a, b)]
    assert values == [Fraction(297, 512), Fraction(294, 512)]
    return dict(n=n, spine=[list(a), list(b)], leaves=list(leaves),
                transported_leaves=list(l), F2_at_half=list(map(str, values)))


def compare(a, b, h):
    """Check the last differing increment and its exact signed polynomial."""
    gaps, mask, curve = a
    other, second, ref = b
    if mask != second:
        i = min(mask ^ second)
        has_i = mask if i in mask else second
        sign = 1 if i in mask else -1
        failures = sum(j > i for j in has_i)
        t = 2*h+2-i
        assert h+2 <= t <= 2*h+1
    else:
        counts = Counter(gaps)
        counts.subtract(other)
        t = max(j for j in counts if counts[j])
        sign, failures = 2 * counts[t], 1
        assert t < h
    assert curve[t+1:] == ref[t+1:]
    diff = curve[t].copy()
    diff.subtract(ref[t])
    # Counter equality in Python 3.10+ treats missing coefficients as zero.
    assert diff == Counter({t+j: sign * (-1)**j * comb(failures, j)
                            for j in range(failures+1)})
    return mask != second


def lower():
    rows = []
    for r, h, mass, prefix in [(1, 12, 21, 0), (2, 15, 27, 1), (3, 14, 29, 2)]:
        step = 2*r+1
        origin = prefix + mass
        n = origin + 2*h + 1
        parts = [g for g in combinations_with_replacement(range(step, h), 3)
                 if sum(g) == mass]
        slots = range(step, h+1, step)
        layouts = tail_pairs = gap_pairs = 0
        for k in range(len(slots)+1):
            family = []
            common = None
            for gaps in parts:
                spine = tuple(range(prefix)) + tuple(accumulate(gaps, initial=prefix))
                assert spine[-1] == origin
                for marks in combinations(slots, k):
                    leaves = tuple(origin+i for i in marks)
                    hist = histogram(n, spine, leaves, r)
                    if common is None:
                        common = hist
                    assert hist == common
                    family.append((gaps, frozenset(marks), increments(n, spine, leaves)))
            layouts += len(family)
            for a, b in combinations(family, 2):
                if compare(a, b, h):
                    tail_pairs += 1
                else:
                    gap_pairs += 1
        assert tail_pairs and gap_pairs
        rows.append(dict(r=r, h=h, n=n, sum_of_three_parts=mass, prefix=prefix,
                         partitions=len(parts), classes=len(slots)+1, layouts=layouts,
                         tail_pairs=tail_pairs, gap_pairs=gap_pairs))
    return rows


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    return dict(upper=upper(), absolute_sites=counterexample(), lower=lower())


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
