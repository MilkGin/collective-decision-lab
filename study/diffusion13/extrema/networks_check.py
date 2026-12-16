"""Exact directed-message certificates for typed rooted-network limits."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import ceil, prod
import json


P = 10**18
KERNEL = ((0, 0, 0, 0, 3, 0, 0),
          (0, 0, 0, 1, 2, 0, 0),
          (0, 0, 0, 1, 0, 1, 2),
          (0, 3, 1, 0, 0, 0, 1),
          (5, 1, 0, 0, 0, 0, 0),
          (0, 0, 4, 0, 0, 0, 0),
          (0, 0, 2, 1, 0, 0, 1))
WEIGHTS = (40, 12, 4, 4, 24, 1, 4)
SLOPE = Fraction(27, 160)


def arcs(matrix):
    return [(i, j) for i, row in enumerate(matrix) for j, c in enumerate(row) if c]


def balanced(matrix, weights):
    assert len(matrix) == len(weights)
    assert all(w > 0 for w in weights)
    for i, row in enumerate(matrix):
        assert len(row) == len(weights) and sum(row) >= 1
        for j, c in enumerate(row):
            assert isinstance(c, int) and c >= 0
            assert weights[i]*c == weights[j]*matrix[j][i]
    return Fraction(sum(w*sum(row) for w, row in zip(weights, matrix)), sum(weights))


def base():
    """Construct the simple graph before any random lifts."""
    adj = {(i, j): set() for i, w in enumerate(WEIGHTS) for j in range(w)}

    def link(x, y):
        assert x != y and y not in adj[x] and x not in adj[y]
        adj[x].add(y)
        adj[y].add(x)

    for i in range(40):
        for j in range(3):
            link((0, i), (4, (3*i+j) % 24))
    for i in range(12):
        link((1, i), (3, i//3))
        for j in range(2):
            link((1, i), (4, 2*i+j))
    for i in range(4):
        link((2, i), (5, 0))
        link((2, i), (3, i))
        link((2, i), (6, i))
        link((2, i), (6, (i+1) % 4))
        link((6, i), (3, i))
    link((6, 0), (6, 1))
    link((6, 2), (6, 3))
    for (i, _), neighbors in adj.items():
        counts = Counter(j for j, _ in neighbors)
        assert tuple(counts[j] for j in range(7)) == KERNEL[i]
    edges = sum(map(len, adj.values()))//2
    assert (len(adj), edges) == (89, 178)
    return dict(order=len(adj), edges=edges)


def products(matrix, z):
    return [prod(z[j, i]**c for j, c in enumerate(row) if c)
            for i, row in enumerate(matrix)]


def iterate(matrix, steps):
    """Start at one half. Round each new failure message down in scale P."""
    z = dict.fromkeys(arcs(matrix), P//2)
    scales = [P**(sum(row)-1) for row in matrix]
    for _ in range(steps):
        t = products(matrix, z)
        new = {(i, j): (P+P*t[i]//(z[j, i]*scales[i]))//2 for i, j in z}
        assert all(z[e] <= v <= P for e, v in new.items())
        if z == new:
            break
        z = new
    return z


def score(matrix, weights, z):
    t = products(matrix, z)
    fail = sum(Fraction(w*v, P**sum(row)) for v, w, row in zip(t, weights, matrix))
    return 1-fail/sum(weights)


def bracket(matrix, weights, low, high):
    assert balanced(matrix, weights) == 4
    floor = iterate(matrix, 100)
    top = {e: v+100 for e, v in floor.items()}
    # Check the supersolution directly after clearing all denominators.
    margins = []
    for (i, j), y in top.items():
        assert P//2 <= y < P
        r = sum(matrix[i])-1
        rhs = prod(top[k, i]**(c-int(k == j))
                   for k, c in enumerate(matrix[i]) if c)
        assert r >= 1
        slack = (2*y-P)*P**(r-1)-rhs
        assert slack > 0
        margins.append(slack//P**(r-1))
    assert Fraction(low) < score(matrix, weights, top) <= score(matrix, weights, floor)
    assert score(matrix, weights, floor) < Fraction(high)
    return dict(weights=list(weights), matrix=[list(row) for row in matrix],
                lower=low, upper=high, scale=P,
                upper_messages={f"{i+1}->{j+1}": y for (i, j), y in top.items()},
                min_scaled_slack=min(margins))


def search():
    """Reproduce the winning rows by enumerating balanced neighbor counts."""
    trials = []
    for b, r, c, j, t, h in product((1, 2), range(1, 7), range(3),
                                    range(4), range(4), range(4)):
        if c*t != (2-c)*h or t+j > 3 or (c == 0 and j+t) or (c == 2 and h):
            continue
        d = 4*b*r
        n_b = 3*d//b
        n_e = (3-b)*n_b//r
        w = ((6-r)*n_e//3, n_b, c*d, d, n_e, j*c*d//4, (2-c)*d)
        rows = ((0, 0, 0, 0, 3, 0, 0),
                (0, 0, 0, b, 3-b, 0, 0),
                (0, 0, 3-j-t, 1, 0, j, t),
                (0, 3, c, 0, 0, 0, 2-c),
                (6-r, r, 0, 0, 0, 0, 0),
                (0, 0, 4, 0, 0, 0, 0),
                (0, 0, h, 1, 0, 0, 3-h))
        matrix = tuple(tuple(x for x, u in zip(row, w) if u)
                       for row, v in zip(rows, w) if v)
        weights = tuple(v for v in w if v)
        assert balanced(matrix, weights) == 4
        upper = score(matrix, weights, iterate(matrix, 55))
        trials.append((upper, [b, r, c, j, t, h], matrix, weights))
    trials.sort(reverse=True)
    assert len(trials) == 180 and trials[0][2:] == (KERNEL, WEIGHTS)
    cap = "0.85501823"
    assert trials[1][0] < Fraction(cap) < Fraction("0.85501831745182")
    return dict(settings=len(trials), best=trials[0][1], others_below=cap)


def two_types():
    bound = Fraction(855, 1000)
    cutoff = 47
    tails = 0
    for a in range(1, 5):
        for u in range(1, a+1):
            A = 1-Fraction(1, 2)**u*(Fraction(1, 2)+Fraction(1, 2**a))**(a-u)
            A -= SLOPE*(a-4)
            assert A > bound
            assert cutoff*(A-bound-u*SLOPE)+u*(1+4*SLOPE-bound) < 0
            tails += 1
    cases = 0
    best = (Fraction(0), [])
    for a in range(1, 5):
        for b in range(a, cutoff):
            for u in range(1, a+1):
                for v in range(1, b+1):
                    if (a, b, u, v) == (3, 6, 3, 6):
                        continue
                    matrix = ((a-u, u), (v, b-v))
                    weights = (v, u)
                    mean = balanced(matrix, weights)
                    # Most cases need only a small number of iterates.
                    for steps in (2, 8, 32):
                        value = score(matrix, weights, iterate(matrix, steps))
                        adjusted = value-SLOPE*(mean-4)
                        if adjusted < bound:
                            break
                    assert adjusted < bound, (a, b, u, v)
                    best = max(best, (adjusted, [a, b, u, v]))
                    cases += 1
    return dict(cases=cases, cutoff=cutoff, tails=tails, strict_bound="0.855",
                largest_certified_cap_rounded_up=str(ceil(best[0]*P))+"/"+str(P),
                largest_cap_at=best[1])


def configuration_comparison():
    # 5 z^4 G'(z), recomputed using coefficients of the Laurent polynomial G.
    # G=1-z^4 + (z^-3-z^-2-z^-1)(-1/5+z^4-4z^5/5)
    G = {0: 1, 4: -1}
    for i, x in ((-3, 1), (-2, -1), (-1, -1)):
        for j, y in ((0, Fraction(-1, 5)), (4, 1), (5, Fraction(-4, 5))):
            G[i+j] = G.get(i+j, 0) + x*y
    deriv = {k+3: 5*k*x for k, x in G.items() if k*x}
    assert deriv == {0: 3, 1: -2, 2: -1, 4: 5, 5: -18, 6: -3, 7: -4}
    z = Fraction(5, 8)
    assert sum(x*z**k for k, x in deriv.items()) == Fraction(40829, 524288)
    lo = Fraction("0.61803398")
    assert lo**2+lo < 1 < z**2+z
    assert 1-lo**4 < Fraction("0.854103")
    return dict(upper="0.854103", derivative_numerator_at_endpoint="40829/524288")


def finite_obstruction():
    lower = Fraction("0.85501831745182")
    q = Fraction("0.335119")
    intercept = Fraction("0.1848")
    delta = q-Fraction("0.317066")
    upper = intercept+2*q
    ratio = (upper-lower)/delta
    assert 0 < ratio < Fraction("0.001091") and upper-q*ratio > 0
    mean_term = (1-intercept)/2
    assert mean_term > q
    cap = (1-Fraction(1, 2**13))*(upper-q*ratio)+mean_term*ratio
    assert cap < Fraction("0.855013") < lower and ceil(14/ratio) == 12841
    return dict(min_root_edges=14, min_nonroots=ceil(14/ratio),
                max_root_ratio=str(ratio), cap_at_13=str(cap))


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    return dict(base=base(), search=search(), finite=finite_obstruction(),
                configuration=configuration_comparison(),
                seven=bracket(KERNEL, WEIGHTS, "0.85501831745182", "0.85501831745183"),
                alternating=bracket(((0, 3), (6, 0)), (2, 1),
                                    "0.85500773130501", "0.85500773130502"),
                two_types=two_types())


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
