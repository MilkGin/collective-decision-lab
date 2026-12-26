"""Exact finite check of the conditional formulas in COUPLING.md."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product


N = 6
EDGES = list(combinations(range(N), 2))
EDGE_BIT = {edge: 1 << i for i, edge in enumerate(EDGES)}
E, F, G = (0, 2), (1, 3), (0, 3)
BASE = set(EDGES) - {(0, 2), (0, 3), (1, 2), (1, 3)}


def mask(edges):
    return sum(EDGE_BIT[edge] for edge in edges)


@lru_cache(maxsize=None)
def connected(alive):
    seen = {0}
    while True:
        old = len(seen)
        for i, j in EDGES:
            if alive & EDGE_BIT[(i, j)] and (i in seen or j in seen):
                seen.update((i, j))
        if len(seen) == old:
            return old == N


def deletion_distribution(added, p):
    shock = [
        EDGE_BIT[e] | EDGE_BIT[f]
        for e, f in combinations(BASE | set(added), 2)
        if (e in added or f in added) and set(e) & set(f)
    ]
    weights = {0: 1}
    a, b = p.numerator, p.denominator - p.numerator
    for deletion in shock:
        next_weights = {}
        for old, weight in weights.items():
            next_weights[old] = next_weights.get(old, 0) + a * weight
            changed = old | deletion
            next_weights[changed] = next_weights.get(changed, 0) + b * weight
        weights = next_weights
    return weights, p.denominator ** len(shock)


def exact_conditional(h, added, distribution):
    weights, denominator = distribution
    available = mask(h | set(added))
    return Fraction(
        sum(weight for removed, weight in weights.items()
            if connected(available & ~removed)),
        denominator,
    )


def formula(a, b, s, t, alpha, beta, p):
    r = 1 - p

    def L(k):
        return 1 - r**k

    def P(i, j, gamma):
        return L(i) * L(j) + gamma * p**2 * (L(i) * r**j + L(j) * r**i)

    pv = P(s, t, beta)
    pu = 1 - (1 - p**2)**a * (1 - alpha * p**2)
    rescue = p**(2 * N - 5) * r**(a + alpha) * (
        L(s) + L(t) + beta * p * (r**s + r**t)
    )
    return P(a, b, alpha) * pv, pu * pv + rescue


def main():
    cases = 0
    for p in (Fraction(1, 3), Fraction(2, 3), Fraction(7, 8)):
        da = deletion_distribution((E, F), p)
        db = deletion_distribution((E, G), p)
        for degrees in product((1, 2), repeat=4):
            for alpha, beta in product((0, 1), repeat=2):
                h = {(4, 5)}
                for i, k in enumerate(degrees):
                    h.update((i, j) for j in range(4, 4 + k))
                if alpha:
                    h.add((0, 1))
                if beta:
                    h.add((2, 3))
                actual = exact_conditional(h, (E, F), da), exact_conditional(h, (E, G), db)
                predicted = formula(*degrees, alpha, beta, p)
                assert actual == predicted, (p, degrees, alpha, beta, actual, predicted)
                a, b, _, _ = degrees
                if a == b == 1:
                    assert actual[0] < actual[1]
                elif b >= a >= 2:
                    assert actual[0] > actual[1]
                cases += 1
    print(f"Verified {cases} conditional formula pairs by exact integer shock enumeration.")


if __name__ == "__main__":
    main()
