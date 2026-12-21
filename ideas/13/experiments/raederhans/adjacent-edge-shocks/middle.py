"""Check that B wins on explicit intervals, using integer tree polynomials."""

from fractions import Fraction
from pathlib import Path
import runpy

tree_polynomials = runpy.run_path(str(Path(__file__).with_name("first_crossing.py")))["tree_polynomials"]


def transform(h, endpoint):
    """Coefficients of (100+100x)^d H((50+endpoint*x)/(100+100x))."""
    result = [h[-1]]
    for k, value in enumerate(reversed(h[:-1]), 1):
        result = [50*a + endpoint*b for a, b in zip(result+[0], [0]+result)]
        if value:
            term = value*100**k
            for i in range(k+1):
                result[i] += term
                term = term*(k-i)//(i+1)
    return result


def check(n, endpoint):
    polynomials = tree_polynomials(n)
    h = [0]*max(map(len, polynomials))
    for scale, poly in zip((-n, n, 1-n), polynomials):
        for i, value in enumerate(poly):
            h[i] += scale*value
    out = transform(h, endpoint)
    assert min(out)>0, (n, next(i for i,v in enumerate(out) if v<=0))
    assert endpoint >= 70 and endpoint**n*n**3 > 100**n
    return len(out)


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    for n in range(14, 56):
        endpoint = 70 if n <= 18 else 75 if n <= 30 else 81
        count = check(n, endpoint)
        print(f"n={n}: all {count} coefficients positive through {endpoint}/100.", flush=True)
    # Uniform estimates for n >= 56, checked at the largest possible initial values.
    n = 56
    assert n**9 < 2**n and n**15 < 3**n
    assert Fraction(1, n) < Fraction(4, 5)**16
    assert Fraction(1, n) < Fraction(2, 5)**4
    assert Fraction(1, n)**2 < Fraction(1, 5)**5
    assert Fraction(2**(n-2), n**8) < 187
    assert 10**n > n**3 * 7**n
    assert 70 + 3*187 + 1 < -8 + (n+2)//2 + (n-3)*(n-4)//4
    print("Uniform tail checks passed.")


if __name__ == "__main__":
    main()
