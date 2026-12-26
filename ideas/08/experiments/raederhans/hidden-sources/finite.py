"""Exact certificates for m independent sources and m + 2 exact reports.

Run with Python 3.10+ and assertions enabled. No inputs or dependencies.
Polynomials are dictionaries from nonnegative exponents to integer coefficients.
"""

from fractions import Fraction
from math import comb


def polynomial(coefficients):
    return {i: c for i, c in enumerate(coefficients) if c}


def monomial(degree, coefficient=1):
    return {degree: coefficient} if coefficient else {}


def add(*terms):
    result = {}
    for term in terms:
        for i, coefficient in term.items():
            result[i] = result.get(i, 0) + coefficient
    return {i: c for i, c in result.items() if c}


def multiply(*factors):
    result = {0: 1}
    for factor in factors:
        product = {}
        for i, a in result.items():
            for j, b in factor.items():
                product[i + j] = product.get(i + j, 0) + a * b
        result = {i: c for i, c in product.items() if c}
    return result


def scale(term, coefficient):
    return multiply(term, monomial(0, coefficient))


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def count_polynomials(m):
    """Unnormalized likelihood numerators for a 3-block or two 2-blocks."""
    a, b = [], []
    for k in range(m + 3):
        a.append(add(monomial(k, choose(m - 1, k)),
                     monomial(k - 2, choose(m - 1, k - 3))))
        b.append(add(monomial(k, choose(m - 2, k)),
                     monomial(k - 1, 2 * choose(m - 2, k - 2)),
                     monomial(k - 2, choose(m - 2, k - 4))))
    return a, b


def gap(a, b, mixture):
    """Return numerator and positive denominator of the risk gap.

    The gap uses a common normalization (1+t)^m. A mixture's prior
    normalizing factor cancels in every posterior probability.
    """
    n = len(a) - 1
    difference = [add(x, scale(y, -1)) for x, y in zip(a, b)]
    numerator, denominator = (difference[n // 2], {0: 4}) if n % 2 == 0 else ({}, {0: 1})
    for k in range((n + 1) // 2):
        mirror = n - k
        if not difference[k] and not difference[mirror]:
            continue
        left, right = mixture[k], mixture[mirror]
        delta = add(multiply(difference[k], right, right),
                    multiply(difference[mirror], left, left))
        total = add(left, right)
        norm = multiply(total, total)
        # Cancel the common power of t to keep the certificate compact.
        common = min(min(delta, default=min(norm)), min(norm))
        delta = {i - common: c for i, c in delta.items()}
        norm = {i - common: c for i, c in norm.items()}
        numerator = add(multiply(numerator, norm), multiply(denominator, delta))
        denominator = multiply(denominator, norm)
    return numerator, denominator


def shift_to_one(poly):
    """Coefficients of P(1+u), computed by Pascal's recurrence."""
    coefficient = [poly.get(i, 0) for i in range(max(poly) + 1)]
    for i in range(1, len(coefficient)):
        for j in range(len(coefficient) - i - 1, len(coefficient) - 1):
            coefficient[j] += coefficient[j + 1]
    return coefficient


def evaluate(poly, at):
    return sum(c * at**i for i, c in poly.items())


def same_fraction(actual, numerator, denominator):
    assert multiply(actual[0], denominator) == multiply(numerator, actual[1])


def lift_invariant(poly):
    """Return t^d P(t+1/t) for d = deg P."""
    degree = max(poly)
    return add(*(monomial(degree + i - 2 * j, c * comb(i, j))
                 for i, c in poly.items() for j in range(i + 1)))


def small_cases():
    t_minus = polynomial([-1, 1])
    t_plus = polynomial([1, 1])
    t2_plus = polynomial([1, 0, 1])
    quadratic_3 = polynomial([1, 3, 1])
    quadratic_1 = polynomial([1, 1, 1])
    base = multiply(monomial(1), t_minus, t_minus)
    a, b = count_polynomials(3)
    same_fraction(gap(a, b, a), scale(base, -2), t_plus)
    same_fraction(gap(a, b, b), base, t_plus)

    a, b = count_polynomials(4)
    same_fraction(gap(a, b, a), scale(multiply(base, t_plus, t_plus), -1),
                  scale(t2_plus, 4))
    same_fraction(gap(a, b, b),
                  multiply(base, t_plus, t_plus, polynomial([1, 6, 1, 6, 1])),
                  scale(multiply(t2_plus, quadratic_1, quadratic_1), 4))

    a, b = count_polynomials(5)
    lead_polynomial = polynomial([36, -66, 11, 3])
    flat_polynomial = polynomial([-8244, 2823, -77, 405, -71, -24, 4])
    common_denominator = multiply(t_plus, polynomial([1, -1, 1]),
                                  quadratic_3, quadratic_3)
    same_fraction(gap(a, b, a),
                  multiply(monomial(1), base, lift_invariant(lead_polynomial)),
                  common_denominator)
    b_polynomial = polynomial([4, 460, 209, 1818, -1126, 1818, 209, 460, 4])
    b_quadratic = polynomial([2, 1, 2])
    same_fraction(gap(a, b, b), multiply(base, b_polynomial),
                  scale(multiply(t_plus, polynomial([1, -1, 1]),
                                 b_quadratic, b_quadratic), 49))
    assert min(shift_to_one(b_polynomial)) > 0

    # lambda_0 = 5t/(8t - t^2 - 1), with f(3) = f(4) = 1/2.
    flat = [add(scale(multiply(monomial(1), x), 5),
                multiply(polynomial([-1, 3, -1]), y)) for x, y in zip(a, b)]
    assert flat[3] == flat[4]
    same_fraction(gap(a, b, flat),
                  multiply(base, lift_invariant(flat_polynomial)),
                  scale(multiply(common_denominator, polynomial([2, -11, 2]),
                                 polynomial([2, -11, 2])), 4))

    # Positive Bernstein coefficients of P_flat'(2+u) on the unit interval.
    derivative = {i - 1: i*c for i, c in flat_polynomial.items() if i}
    power = shift_to_one(polynomial(shift_to_one(derivative)))
    degree = len(power) - 1
    bernstein = [sum(Fraction(power[i] * comb(j, i), comb(degree, i))
                     for i in range(j + 1)) for j in range(degree + 1)]
    assert min(bernstein) > 0
    for poly, below, above in [(flat_polynomial, 64134756, 64134757),
                               (lead_polynomial, 69854038, 69854039)]:
        for numerator, sign in [(below, -1), (above, 1)]:
            odds = Fraction(numerator, 10**8 - numerator)
            assert sign * evaluate(poly, odds + 1 / odds) > 0
    print("m=3,4,5 exact identities, root brackets, and signs passed")


def finite_certificates():
    for m in range(6, 41):
        a, b = count_polynomials(m)
        numerator, denominator = gap(a, b, a)
        assert all(c >= 0 for c in denominator.values()) and denominator
        coefficient = shift_to_one(numerator)
        assert coefficient[0:2] == [0, 0]
        assert all(c > 0 for c in coefficient[2:])
        assert evaluate(numerator, 2) == sum(coefficient) > 0
    print("m=6..40 all-q certificates passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    small_cases()
    finite_certificates()
