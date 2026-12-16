"""Exact corner inequalities and finite two-hub trees at varying deadlines."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from math import prod


def f(j):
    return 1-F(1, 2**j)


def phi(c, j):
    if c and j == c+1:
        return F(1, 4)
    if not 1 <= j <= c:
        return F(0)
    return F(1, 2) if j == 1 else F(5, 8)


def corners():
    """Check all degrees using the affine tail in c and a bound for m>=6."""
    levels = [F(0), F(1, 4), F(1, 2), F(5, 8)]
    for c, G in enumerate(levels):
        penalties = [phi(c, j)-(F(1, 2**(j+1)) if j == c and c else 0)
                     for j in range(c+2)]
        assert max(penalties) == G
        assert F(c, 2)-G >= F(c, 4)
    # For c>=3 the maximum is attained at j=2 and phi never exceeds 5/8.
    # For m>=6, b/2+3z/2 >= m/2 and total negative terms in J0 <= 2.
    # Hence J0 >= 1, enough even for path sites and for G + 1/8.
    assert F(6, 2)-2 >= max(1, max(levels)+F(1, 8))
    ordinary = paths = tight = 0
    for m in range(6):
        # Past this last c, G and phi are constant, W is increasing,
        # and both choices for a distinguished child have been tested.
        for c in range(m, max(m+1, 3)+1):
            for b in range(m+1):
                z = m-b
                for a in (0, 1):
                    W = F(c-m, 4*2**m)
                    tau = F(1, 2) if a else 3*f(m)/2
                    J = F(b, 2)+f(a+b)+phi(c, a+b)-f(m)/2+W+F(3*z, 2)-tau
                    margin = F(1, 8) if c and (m or a) else 0
                    assert J >= levels[min(c, 3)]+margin
                    ordinary += 1
                    if not c:
                        continue
                    for selected in (0, 1):
                        if selected > m or 1-selected > c-m:
                            continue
                        for y in range(a, 2):
                            next_y = 1-(1-F(y, 2))*F(1, 2**(m-selected))
                            need = (1+next_y-(1-a)*y)/2
                            actual = J+(1-y)*W
                            assert actual >= need
                            tight += actual == need
                            paths += 1
                            if a == b == c == 1:
                                # With the former zero weight for two marked
                                # neighbors this path inequality would fail.
                                assert actual == need == F(3, 4)
                                assert actual-phi(1, 2) < need
    # Exact comparisons at depth one. From b=4 on replace the logarithmic
    # term by its supremum, and use monotonicity of the other terms.
    for b in range(5):
        credit = F(b, 2)+f(b)/2+phi(b, b)
        inv = 1/(1-f(b)/2) if b < 4 else F(2)
        ratio = F(8, 5)**credit.numerator / inv**(2*credit.denominator)
        assert ratio >= 1 and (ratio == 1) == (b in (0, 2))
    # Residual at the lower member of a pair with two one-seed terminals.
    for w in (0, 1):
        for y in (0, F(1, 2)):
            assert F(w, 4)+(1-y)*F(1-w, 4) >= F(1, 8)
    return dict(ordinary=ordinary, path=paths, tight_path=tight,
                automatic_from_m=6, depth_one_tail_from_b=4)


def family(n, length, m, common):
    tree = [[] for _ in range(length+1)]
    for j in range(length):
        tree[j].append(j+1)
        tree[j+1].append(j)

    def append(v):
        tree[v].append(len(tree))
        tree.append([v])
        return len(tree)-1

    a, b = set(), set()
    for hub, seeds in ((0, a), (length, b)):
        for _ in range(m):
            center = append(hub)
            seeds.update((append(center), append(center)))
    for _ in range(common):
        v = append(length)
        a.add(v)
        b.add(v)
    while len(tree) < n:
        append(0)
    assert len(tree) == n
    triples = [Counter((v in seeds, len(row), sum(w in seeds for w in row))
                       for v, row in enumerate(tree)) for seeds in (a, b)]
    assert triples[0] == triples[1]
    return tree, a, b


def curve(tree, seeds, stop):
    """Probability of no open path on each oriented branch, in exact fractions."""
    miss = [F(v not in seeds) for v in range(len(tree))]
    counts = [len(tree)-sum(miss)]
    branch = {(i, j): miss[i] for i, row in enumerate(tree) for j in row}
    for _ in range(stop):
        fail = {edge: (1+x)/2 for edge, x in branch.items()}
        miss = [F(i not in seeds)*prod(fail[j, i] for j in row)
                for i, row in enumerate(tree)]
        branch = {(i, j): miss[i]/fail[j, i] for i, j in branch}
        counts.append(len(tree)-sum(miss))
    return counts


def direct(tree, seeds):
    """Enumerate every open graph and run simultaneous breadth-first search."""
    edges = [(i, j) for i, row in enumerate(tree) for j in row if j > i]
    stop = len(tree)-1
    totals = [0]*(stop+1)
    for mask in range(1 << stop):
        graph = [[] for _ in tree]
        for bit, (i, j) in enumerate(edges):
            if mask >> bit & 1:
                graph[i].append(j)
                graph[j].append(i)
        reached = wave = seeds
        totals[0] += len(seeds)
        for t in range(1, stop+1):
            wave = {j for i in wave for j in graph[i]}-reached
            reached = reached | wave
            totals[t] += len(reached)
    return [F(x, 1 << stop) for x in totals]


def constructions():
    states = 0
    for length in (3, 4):
        n = length+9
        tree, a, b = family(n, length, 1, 1)
        for seeds in (a, b):
            assert curve(tree, seeds, n-1) == direct(tree, seeds)
            states += 1 << (n-1)
    cases = 0
    for n in (128, 201, 512):
        m = 1
        while n*5**m > 8**m:
            m += 1
        common = (m-1).bit_length()
        limit = (n-1).bit_length()
        for t in range(3, limit+5):
            length = min(t, limit)
            tree, a, b = family(n, length, m, common)
            va, vb = (curve(tree, seeds, length+5) for seeds in (a, b))
            assert va[-1] == va[-2] and vb[-1] == vb[-2]
            deficit = F(n, 2)-va[t]+vb[t]
            assert deficit <= 2*m+F(common+length, 2)+6
            cases += 1
    return dict(layout_edge_states=states, size_deadline_cases=cases)


def second_step():
    """All increasing trees through seven vertices. Counts scaled by 2**n."""
    layouts = trees = 0
    for n in range(2, 8):
        unit = 1 << n
        for parents in product(*(range(i) for i in range(1, n))):
            trees += 1
            tree = [[] for _ in range(n)]
            for i, j in enumerate(parents, 1):
                tree[i].append(j)
                tree[j].append(i)
            groups = {}
            for mask in range(unit):
                layouts += 1
                j = [sum((mask >> w) & 1 for w in row) for row in tree]
                key = tuple(sorted((mask >> i & 1, len(row), j[i])
                                   for i, row in enumerate(tree)))
                b = U = V = P = W = R = 0
                for i in range(n):
                    if mask >> i & 1:
                        continue
                    nb = [w for w in tree[i] if not mask >> w & 1]
                    pi = unit-(unit >> j[i])
                    b += j[i]*unit
                    U += pi*len(nb)//2
                    V += (unit-pi)*len(nb)*(pi > 0)
                    if nb:
                        P += pi
                        W += pi//2+max(0, pi-unit//2)
                    # Failure by time two requires no immediate transmission
                    # and no two-edge transmission via any unseeded neighbor.
                    miss = unit-pi
                    for v in nb:
                        den = 1 << (1+j[v])
                        assert miss % den == 0
                        miss = miss//den*(1+den//2)
                    R += unit-pi-miss
                assert 0 <= U-R <= P and U-2*R <= W
                assert 2*(2*R-U) <= (n-1)*unit-b-V
                assert 3*(b+V-2*W) >= 4*P
                groups.setdefault(key, []).append(R)
            assert all(16*(max(row)-min(row)) <= 3*(n-1)*unit
                       for row in groups.values())
    return dict(trees=trees, layouts=layouts)


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    return dict(corners=corners(), construction=constructions(), deadline_two=second_step())


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
