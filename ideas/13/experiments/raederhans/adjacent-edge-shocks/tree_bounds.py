"""Exact tree sum, with a lower correction for extra edges. Standard library."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb


@lru_cache(None)
def exponential(degrees, shifts, remaining, inv):
    """Sum over words of length remaining, with given initial powers shifts."""
    dp = [1] + [0] * remaining
    for q, s in zip(degrees, shifts):
        powers = [comb(k+s, 2) + q*(k+s) for k in range(remaining+1)]
        if isinstance(inv, int) and inv > 2 and inv & (inv-1) == 0:
            # One shift per monomial when encoding all coefficients at once.
            bits = inv.bit_length()-1
            dp = [sum((comb(i,j)*dp[i-j]) << (bits*powers[j]) for j in range(i+1))
                  for i in range(remaining+1)]
        else:
            weights = [inv**k for k in powers]
            dp = [sum(comb(i,j) * weight * dp[i-j] for j, weight in enumerate(weights[:i+1]))
                  for i in range(remaining+1)]
    return dp[-1]


def tree_sum(n, missing, p):
    """Tree sum with vertex weights given by the current missing degrees."""
    L = n-2
    q = [sum(v in e for e in missing) for v in range(n)]
    inv = p.denominator if p.numerator == 1 else 1/p
    total = 0
    for j in range(len(missing)+1):
        for forest in combinations(missing, j):
            components = []
            shifts = [0]*n
            for a,b in forest:
                other = {a,b}
                for comp in components[:]:
                    if len(comp & other) == 2:
                        break
                    if comp & other:
                        components.remove(comp)
                        other.update(comp)
                else:
                    components.append(other)
                    shifts[a] += 1
                    shifts[b] += 1
                    continue
                break
            else:
                for v in set().union(*components):
                    shifts[v] -= 1
                for vertices in product(*components):
                    count = shifts.copy()
                    for v in vertices:
                        count[v] += 1
                    qs, ns = zip(*sorted(zip(q, count)))
                    assert sum(ns) == j
                    total += (-1)**j * exponential(qs, ns, L-j, inv)
    return total * p**comb(L,2)


def pair(n, p):
    a = tree_sum(n, ((0,1),(2,3)), p)
    B = ((0,1),(0,2))
    b = tree_sum(n, B, p)
    error = 0
    for v,w,mult in [(0,3,n-3),(1,2,1),(1,3,2*(n-3)),(3,4,comb(n-3,2))]:
        times = 2*(n-2)-2-sum((v in e)+(w in e) for e in B)
        error += mult * p**times * tree_sum(n, B+((v,w),), p)
    return a, b, error


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    print("n | W_A | W_B | correction before scaling | lower margin")
    margins = {}
    for n in range(9, 32):
        a, b, error = pair(n, Fraction(1, 2))
        gap = b - a - Fraction(n-1, n)*error
        assert gap > 0, (n, gap)
        margins[n] = gap
        print(n, *(f'{float(x):.6f}' for x in (a, b, error, gap)))
        if n == 9:
            print("Exact n=9 lower margin:", gap)
    assert min(margins.values()) == margins[9] == Fraction(45027997, 50331648)

    # The analytic tail uses only inequalities valid for all n >= 32.
    n = 32
    L = n-2
    assert 2*n**5*2**4 <= 2**L
    assert n**2*2**3 <= 2**(L//2)
    assert n**6 <= 2**L
    assert 2*n**2 <= 2**(2*n-8)
    print("All bounds passed.")


if __name__ == '__main__':
    main()
