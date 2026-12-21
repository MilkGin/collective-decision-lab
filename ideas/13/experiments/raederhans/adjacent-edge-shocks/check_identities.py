"""Check the isolation and finite-size identities using exact rational arithmetic."""

from fractions import Fraction
from itertools import combinations


def elementary_symmetric(values):
    coefficients = [Fraction(1)]
    for value in values:
        coefficients.append(Fraction(0))
        for j in range(len(coefficients) - 1, 0, -1):
            coefficients[j] += coefficients[j - 1] * value
    return coefficients


def isolation_probability(p, weights):
    d = len(weights)
    return sum(
        (-1) ** j * coefficient * p ** (j * d - j * (j + 1) // 2)
        for j, coefficient in enumerate(elementary_symmetric(weights))
    )


def direct_sum(n, p, missing):
    neighbors = [set(range(n)) - {v} for v in range(n)]
    for u, v in missing:
        neighbors[u].remove(v)
        neighbors[v].remove(u)
    return sum(
        isolation_probability(p, [p ** (len(neighbors[u]) - 1) for u in nbrs])
        for nbrs in neighbors
    )


def integrate_product(n, p, powers):
    """Integrate product of g_0,g_1,g_2 with given powers as in (3)."""
    coefficients = elementary_symmetric([
        p ** (-j) for j, count in enumerate(powers) for _ in range(count)
    ])
    return sum(
        (-1) ** k * coefficient * p ** (((4 * n - 7) * k - k * k) // 2)
        for k, coefficient in enumerate(coefficients)
    )


def classified_difference(n, p):
    """Equation (4)."""
    rows = [
        (n - 3, (n - 4, 2, 1)),
        (2, (0, n - 3, 1)),
        (1, (0, 0, n - 3)),
        (-(n - 4), (n - 5, 4, 0)),
        (-4, (0, n - 4, 2)),
    ]
    return sum(count * integrate_product(n, p, powers) for count, powers in rows)


def direct_isolation(n, p, weights):
    """Independent finite enumeration of internal shocks for a small star."""
    edges = list(combinations(range(n), 2))
    result = Fraction(0)
    for mask in range(1 << len(edges)):
        incident = set()
        for j, pair in enumerate(edges):
            if mask & (1 << j):
                incident.update(pair)
        probability = (1 - p) ** mask.bit_count() * p ** (len(edges) - mask.bit_count())
        for vertex in set(range(n)) - incident:
            probability *= 1 - weights[vertex]
        result += probability
    return result


def main():
    classification_cases = 0
    recurrence_cases = 0
    enumeration_cases = 0
    for n in range(5, 15):
        for p in (Fraction(1, 4), Fraction(3, 5), Fraction(19, 20)):
            a = direct_sum(n, p, [(0, 1), (2, 3)])
            b = direct_sum(n, p, [(0, 1), (0, 2)])
            assert b - a == classified_difference(n, p)
            classification_cases += 1
            for d in (n - 3, n - 2):
                h = p ** (n - 2)
                assert isolation_probability(p, [h] * (d + 1)) == (
                    isolation_probability(p, [p * h] * d)
                    - h * p ** d * isolation_probability(p, [h] * d)
                )
                recurrence_cases += 1
    for d in range(1, 6):
        for p in (Fraction(2, 3), Fraction(7, 8)):
            weights = [p ** (i + 1) for i in range(d)]
            assert direct_isolation(d, p, weights) == isolation_probability(p, weights)
            enumeration_cases += 1
    print(f"Classification differences: {classification_cases} exact checks.")
    print(f"Recurrence: {recurrence_cases} exact checks.")
    print(f"Internal shock enumeration: {enumeration_cases} exact checks.")


if __name__ == "__main__":
    main()
