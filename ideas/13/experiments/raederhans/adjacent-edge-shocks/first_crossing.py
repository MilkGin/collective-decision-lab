"""Exact derivative bounds on 0 <= p <= 1/2. See FIRST.md."""

from fractions import Fraction
from math import comb
from pathlib import Path
import runpy

# Load the sibling script by its path so python -I also works.
trees = runpy.run_path(str(Path(__file__).with_name("tree_bounds.py")))


def unpack(value, bits):
    """Recover nonnegative coefficient digits of P from P(2**-bits)."""
    denominator = value.denominator
    assert denominator & (denominator - 1) == 0
    degree = (denominator.bit_length()-1 + bits-1)//bits
    packed = value.numerator << (degree*bits - (denominator.bit_length()-1))
    mask = (1 << bits) - 1
    return [(packed >> (bits*i)) & mask for i in reversed(range(degree+1))]


def tree_polynomials(n):
    # At most n^(n-2) trees, each paired with at most C(n,2) edges.
    bits = (n**n).bit_length()
    p = Fraction(1, 1 << bits)
    polynomials = [unpack(p*x, bits) for x in trees["pair"](n, p)]
    trees["exponential"].cache_clear()
    a, b, j = polynomials
    # A second, ordinary evaluation with the same enumeration and direct powers.
    for coeffs, observed in zip(polynomials, trees["pair"](n, Fraction(1, 2))):
        assert sum(Fraction(v, 1 << i) for i, v in enumerate(coeffs)) == observed/2
    trees["exponential"].cache_clear()
    assert a[0] == 8 and b[0] == j[0] == 0
    assert sum(a) == (n-2)**2 * n**(n-4)
    assert sum(b) == (n-1)*(n-3) * n**(n-4)
    assert sum(j) == (comb(n, 2)-2-(n-1))*sum(b)
    return polynomials


def check(n):
    polynomials = tree_polynomials(n)
    a, b, j = polynomials
    # H = (p W_B - p W_A - p J_B)' - (n+2) - (n-3)(n-4) p.
    h = [0]*(max(map(len, polynomials))-1)
    for sign, coeffs in ((-1, a), (1, b), (-1, j)):
        for i, v in enumerate(coeffs[1:]):
            h[i] += sign*(i+1)*v
    h[0] -= n+2
    h[1] -= (n-3)*(n-4)
    # Coefficients of (2+2x)^d H(x/(2+2x)).
    d = len(h)-1
    transformed = [0]*(d+1)
    for i, v in enumerate(h):
        if v:
            term = v << (d-i)
            for j in range(d-i+1):
                transformed[i+j] += term
                term = term*(d-i-j)//(j+1)
    assert transformed[0] == 0 and min(transformed[1:]) > 0
    return d


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    for n in range(10, 32):
        degree = check(n)
        print(f"n={n}: constant zero, all {degree} other coefficients positive.", flush=True)
    n = 32
    L = n-2
    assert n**2 * 2**(2-L//2) <= Fraction(1, 8)
    assert (n**3 * Fraction(2)**(2-L) + Fraction(8, 7)*n**5*Fraction(2)**(4-L)
            + Fraction(2)**(L-L*L//12)) < Fraction(3, 5)
    assert Fraction(1+comb(L, 2), (n-3)*(n-4)) < Fraction(11, 20)
    assert (1+2*n)*n**2 * Fraction(2)**(8-n) < Fraction(1, 200)
    print("Tail inequalities passed.")


if __name__ == "__main__":
    main()
