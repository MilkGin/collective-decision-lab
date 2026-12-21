"""Read-only checks of every published coefficient and rational root interval."""

from fractions import Fraction
import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAST = 14


def numerator(poly, p):
    a, b = p.numerator, p.denominator
    d = len(poly)-1
    return sum(v*a**i*b**(d-i) for i, v in enumerate(poly) if v)


def sign(x):
    return (x > 0) - (x < 0)


def bernstein(poly, degree):
    """Unnormalized integer counts in the common shock space."""
    out = [0]*(degree+1)
    for i, x in enumerate(poly):
        if x:
            v = x
            for j in range(degree-i+1):
                out[i+j] += v
                v = v*(degree-i-j)//(j+1)
    return out


def verify(n):
    r = json.loads((HERE/f"n{n}.json").read_text(encoding="utf-8"))
    assert r["n"] == n
    m = n*comb(n-1, 2)-4*(n-2)+1
    a, b, diff = r["matching"], r["adjacent"], r["difference"]
    assert len(a) == m and len(b) == len(diff) == m+1
    assert sum(a) == sum(b) == 1
    assert diff == [u-v for u, v in zip(a+[0], b)]
    left, right = bernstein(a, m), bernstein(b, m)
    # A has one dummy shock. Success is increasing in the set of absent shocks.
    for counts in (left, right):
        assert counts[0] == 0 and counts[-1] == 1
        assert all(0 <= counts[k] <= comb(m, k) for k in range(m+1))
        assert all(counts[k]*(m-k) <= counts[k+1]*(k+1) for k in range(m))

    lo, hi, f = r["p_factor"], r["one_minus_p_factor"], r["reduced"]
    assert lo == (n-2)+2*(comb(n-1, 2)-2)+comb(n-2, 2)-1
    assert hi == (n-2)//2
    assert r["endpoint_values"] == [f[0], sum(f)] and f[0] == 8 and sum(f)>0
    # Reconstruct the original polynomial from the reduced one, without division.
    original = [0]*lo + f
    for _ in range(hi):
        original = [u-v for u, v in zip(original+[0], [0]+original)]
    assert original == diff
    transformed = bernstein(f, len(f)-1)
    assert transformed == r["descartes_coefficients"]
    assert [u-v for u, v in zip(left, right)] == [0]*lo + transformed + [0]*hi
    nz = [(i, sign(v)) for i, v in enumerate(transformed) if v]
    changes = [[i,j] for (i,s),(j,t) in zip(nz,nz[1:]) if s != t]
    assert changes == r["sign_changes"] and len(changes) == (0 if n == 8 else 2)
    half = Fraction(1, 2)
    assert r["half_denominator_power_of_two"] == m
    assert r["half_numerator"] == numerator(diff, half)
    assert sign(numerator(f, half)) == (1 if n == 8 else -1)
    assert r["exactly_two_crossings"] == (n >= 9)
    intervals = [(Fraction(u), Fraction(v)) for u, v in r["root_brackets"]]
    assert len(intervals) == len(changes)
    for k, (u, v) in enumerate(intervals):
        assert 0 < u < v < 1 and v-u <= Fraction(1, 2**45)
        assert v < half if k == 0 else u > half
        assert sign(numerator(f, u)) == (-1)**k
        assert sign(numerator(f, v)) == (-1)**(k+1)
    if n == 9:
        derivative = [-i*v for i, v in enumerate(diff[lo:])][1:]
        assert numerator(derivative, half) < 0
    print(f"n={n}, sign variations={len(changes)}, intervals={r['root_brackets']}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    for n in range(8, LAST+1):
        verify(n)
