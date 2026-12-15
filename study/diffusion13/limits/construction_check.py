"""Exact finite tree checks for the first-bit construction, p=1/2, r=1."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt, prod
import json


def distances(tree, seeds):
    d = [len(tree)] * len(tree)
    queue = list(seeds)
    for i in queue:
        d[i] = 0
    for i in queue:
        for j in tree[i]:
            if d[j] > d[i]+1:
                d[j] = d[i]+1
                queue.append(j)
    return d


def summary(tree, seeds):
    """Induced radius-one balls are stars. Include root and neighbor colors."""
    return Counter((i in seeds, len(nbr), sum(j in seeds for j in nbr))
                   for i, nbr in enumerate(tree))


def cavity(tree, seeds, t):
    """Seed-to-target failure probabilities for times t-1 and t.

    A directed message on i -> j omits the component across that edge.
    Products are exact because the branches of a tree are disjoint.
    """
    q = [F(i not in seeds) for i in range(len(tree))]
    msg = {(i, j): q[i] for i, nbr in enumerate(tree) for j in nbr}
    for _ in range(t):
        prev = q
        factors = {(i, j): (1+v)/2 for (i, j), v in msg.items()}
        q = [F(0) if i in seeds else prod((factors[j, i] for j in nbr), start=F(1))
             for i, nbr in enumerate(tree)]
        msg = {(i, j): q[i]/factors[j, i] for i, j in msg}
    return prev, q


def enumerate_states(tree, seeds, t):
    """Independent reference implementation for small trees only."""
    assert t < len(tree)  # Unreachable vertices have distance len(tree).
    edges = [(i, j) for i, nbr in enumerate(tree) for j in nbr if i < j]
    states = 1 << len(edges)
    counts = [[0]*len(tree) for _ in range(2)]
    for mask in range(states):
        opened = [[] for _ in tree]
        for k, (i, j) in enumerate(edges):
            if mask & (1 << k):
                opened[i].append(j)
                opened[j].append(i)
        for i, d in enumerate(distances(opened, seeds)):
            counts[0][i] += d > t-1
            counts[1][i] += d > t
    return tuple([F(x, states) for x in row] for row in counts)


def evaluate(tree, a, b, t):
    """Check the block assumptions, then compute exp(-L) and D, h=0."""
    n = len(tree)
    assert all(len(set(nbr)) == len(nbr) and all(i != j and i in tree[j] for j in nbr)
               for i, nbr in enumerate(tree))
    assert sum(map(len, tree)) == 2*(n-1) and max(distances(tree, {0})) < n
    assert t >= 3 and 2 <= distances(tree, a)[0] < t <= distances(tree, b)[0]
    assert summary(tree, a) == summary(tree, b)
    (prev, fa), (_, fb) = (cavity(tree, seeds, t) for seeds in (a, b))
    return prev[0], sum(fb[1:])-sum(fa[1:])-F(n-1, 2)


def f(j):
    return 1-F(1, 2**j)


def phi(c, j):
    if not 1 <= j <= c:
        return F(0)
    return F(1, 2) if j == 1 else F(5, 8)


def beta(c, j):
    return F(1, 2**(j+1)) if j == c and c >= 1 else F(0)


def scalar():
    """All cube corners in (star-scalar), with both integer tails removed."""
    G = [F(0), F(1, 4), F(1, 2), F(5, 8)]
    for c in range(4):
        assert max(phi(c, j)-beta(c, j) for j in range(c+2)) == G[c]
    # For c>=3, j=2 attains 5/8, the universal upper bound on phi-beta.
    # For m=b+z>=6 the left side is >= m/2, the right side <=21/8.
    assert F(6, 2) >= max(G)+F(1, 2)+F(3, 2)+F(1, 8)
    corners = tight = 0
    for m in range(6):
        for b in range(m+1):
            z = m-b
            for a in (0, 1):
                # Beyond this c, phi and G are constant. The only changing
                # term on either side is +(c-m)2^(-m)/4 on the left.
                last = max(3, b+a, m)
                assert F(1, 4*2**m) > 0
                for c in range(m, last+1):
                    lhs = (F(b, 2)+f(b+a)+phi(c, b+a)+F(3*z, 2)
                           + F(c-m, 4*2**m))
                    rhs = G[min(c, 3)]+f(m)/2+(F(1, 2) if a else 3*f(m)/2)
                    assert lhs >= rhs
                    if c >= 1 and (b+a >= 1 or z >= 1):
                        assert lhs-rhs >= F(1, 8)
                    corners += 1
                    tight += lhs == rhs

    # At depth one, b<=3 is finite. For b>=4 the left side increases,
    # whereas g(f(b)) <= 2 ln 2 / ln(8/5). Compare integer powers exactly.
    def depth_one(b):
        lhs = F(b, 2)+f(b)/2+phi(b, b)
        inv = 1/(1-f(b)/2) if b < 4 else F(2)
        return (8**lhs.numerator * inv.denominator**(2*lhs.denominator)
                - 5**lhs.numerator * inv.numerator**(2*lhs.denominator))

    for b in range(5):
        result = depth_one(b)
        assert result >= 0 and (result == 0) == (b in (0, 2))

    # Before any pair deductions, each A-seed retains c/4. Checking
    # c<=3 suffices because G is constant thereafter. For a pair with
    # k,j>=1 seed neighbors the largest total deduction is at k=j=1.
    for c, penalty in enumerate(G):
        assert F(c, 2)-penalty >= F(c, 4)
    assert 2*F(1, 2**(1+1+1)) == F(1, 4)
    return dict(corners=corners, tight=tight, automatic_from_m=6,
                depth_one_tail_from_b=4)


def branches(m, s):
    """Two length-six bridges, main supports at h,u, auxiliaries at u,v."""
    ell = 1+isqrt(m-1)
    tree = [[] for _ in range(13)]
    a, b = set(), set()

    def edge(i, j):
        tree[i].append(j)
        tree[j].append(i)

    for i in range(12):
        edge(i, i+1)
    for hub, count, seeds in ((0, m, a), (6, m, b), (6, ell, a), (12, ell, b)):
        for _ in range(count):
            support = len(tree)
            tree.append([])
            edge(hub, support)
            for _ in range(s):
                tip = len(tree)
                tree.append([])
                edge(support, tip)
                seeds.add(tip)
    return tree, a, b, ell


def family(m, s):
    tree, a, b, ell = branches(m, s)
    failure, D = evaluate(tree, a, b, 4)
    assert len(tree) == 13+2*(s+1)*(m+ell)
    miss = 1-f(s)/2
    assert failure == miss**m  # L is determined exactly, with no floating logs.
    main, aux = 1-miss**m, 1-miss**ell
    # Independently sum the count difference from the three types of sites.
    # The marked branches cancel. The other branches have expected count
    # (1/2+s/4) times their hub's success probability.
    unmarked = F(2+s, 4)*(m*aux-ell*main)
    hubs_except_h = -main
    bridges = F(3, 4)*(aux-main)
    assert D == unmarked+hubs_except_h+bridges-F(len(tree)-1, 2)
    # The leading cost per main branch is 1/2+3s/4. For s=2 this is 2.
    target = F(2+3*s, 4)
    assert 0 < -D-target*m <= (8+(1+s)*ell+F(2+s, 4)*(ell+m*miss**ell))
    return -D/m, len(tree)


def pair_controls():
    """Internal A-seeds on an eleven-vertex path. Sites 4 and 5 form a
    terminal pair under B. Its lower member can be in A, have an A child,
    or have a nonseed child. Cross-check each layout by all edge masks.
    """
    tree = [[j for j in (i-1, i+1) if 0 <= j < 11] for i in range(11)]
    b = {3, 6}
    assert cavity(tree, b, 3) == enumerate_states(tree, b, 3)
    deficits = []
    for second in (5, 6, 8):
        a = {2, second}
        assert cavity(tree, a, 3) == enumerate_states(tree, a, 3)
        failure, D = evaluate(tree, a, b, 3)
        assert failure == F(3, 4)
        # -D >= 2 L / ln(8/5) after clearing the denominator and exponentiating.
        assert F(8, 5)**(-D.numerator)*failure**(2*D.denominator) >= 1
        deficits.append(str(-D))
    return dict(path_deficits=deficits, layout_edge_states=4*2**10)


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    cases = max_n = 0
    rates = []
    for s in (1, 2, 3):
        prev = None
        for m in (1, 2, 3, 4, 5, 9, 16, 25, 64, 256):
            cost, n = family(m, s)
            max_n = max(max_n, n)
            cases += 1
            if s == 2 and m in (1, 4, 16, 64, 256):
                assert prev is None or cost < prev
                prev = cost
                # Report a downward-rounded value. All preceding tests are exact.
                rates.append(dict(m=m, deficit_per_main_floor_millionths=cost*10**6//1))
    return dict(scalar=scalar(), controls=pair_controls(), blocks=cases,
                largest_tree=max_n, s2_rates=rates)


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
