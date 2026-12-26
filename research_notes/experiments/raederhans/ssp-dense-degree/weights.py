"""Evaluate dense-output weights. No new right-hand side evaluations are needed."""
import argparse
import json
from fractions import Fraction as F
from math import asin, atan, ceil, comb, cos, floor, fsum, pi, sin, sqrt, tan
from pathlib import Path


def from_probabilities(q, x):
    out = [None] * len(q)
    tail = 0
    for j in reversed(range(len(q))):
        tail += q[j] / (j+1)
        out[j] = x * tail
    return out


def exact_weights(s, x):
    """Minimum-degree values in the certified range, using rational arithmetic."""
    x = F(x)
    if not 0 <= x <= 1 or s < 2:
        raise ValueError("require s >= 2 and 0 <= x <= 1")
    n = s - 1
    if s <= 4:
        return [x - n*x*x/s] + [x*x/s]*n
    if s == 5:
        return from_probabilities([(1-x)**2, F(0), 2*x*(1-x), F(0), x*x], x)
    table = json.loads(Path(__file__).with_name("certificates.json").read_text("utf-8"))
    record = next((a for a in table[::2] if a["n"] >= n), None)
    if record is None:
        raise ValueError(f"exact table ends at s={table[-2]['n']+1}")
    m = record["n"]
    t = [F(1), 2*x-1]
    while len(t) < record["d"]-2:
        t.append(2*t[1]*t[-1]-t[-2])
    c = [sum(a*b for a, b in zip(row, t))/record["scale"] for row in record["upper"]]
    q = [1-x] + [x*(1-x)*cj for cj in c] + [x]
    for j in range(1, m):
        q[0] -= q[j]*(m-j)/m
        q[m] -= q[j]*j/m
    if n < m:
        # Mark j of m positions, sample n without replacement.
        total = comb(m, n)
        h = [F(0)]*(n+1)
        for j, mass in enumerate(q):
            for k in range(max(0, n-m+j), min(j, n)+1):
                h[k] += mass * comb(j, k) * comb(m-j, n-k) / total
        q = h
    return from_probabilities(q, x)


def spectral_weights(s, x):
    """Constructive upper bound for arbitrary s. Floating-point evaluation."""
    x = float(x)
    if not 0 <= x <= 1 or s < 2:
        raise ValueError("require s >= 2 and 0 <= x <= 1")
    if x == 0 or x == 1:
        return [x/s]*s
    n = s-1
    size = ceil(pi/atan(1/sqrt(n)))
    if n*tan(pi/size)**2 > 1:
        size += 1
    alpha = pi/size
    t = 2*asin(sqrt(x))
    c = cos(alpha)
    re = [sin(k*alpha)*cos(k*t) for k in range(1, size)]
    im = [sin(k*alpha)*sin(k*t) for k in range(1, size)]
    q = [0.0]*s
    for j in range(1, size):
        w = n*(c-cos(j*alpha))/(2*c)
        if j == 1 or j == size-1:
            w = 0.0 if j == 1 else float(n)
        basis = [sin(k*j*alpha) for k in range(1, size)]
        real = fsum(a*b for a, b in zip(basis, re))
        imag = fsum(a*b for a, b in zip(basis, im))
        probability = (real*real + imag*imag)*(2/size)**2
        k = floor(w)
        q[k] += probability*(1-(w-k))
        if k < n:
            q[k+1] += probability*(w-k)
    return from_probabilities(q, x)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s", type=int)
    parser.add_argument("x", type=F, help="fraction or decimal in [0,1]")
    parser.add_argument("--spectral", action="store_true",
                        help="general construction, not necessarily minimum degree")
    args = parser.parse_args()
    evaluate = spectral_weights if args.spectral else exact_weights
    for i, value in enumerate(evaluate(args.s, args.x), 1):
        print(i, value)
