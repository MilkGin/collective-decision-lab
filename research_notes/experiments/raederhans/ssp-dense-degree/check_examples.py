"""Cross-check the evaluation routines against the original RK conditions."""
import json
import sys
from fractions import Fraction as F
from math import fsum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from weights import exact_weights, spectral_weights
from verify import lower, nonnegative, require, upper


def check_values(b, s, x, tolerance):
    n = s - 1
    add = sum if tolerance == 0 else fsum
    require(len(b) == s, "length")
    require(abs(add(b)-x) <= tolerance, "order one")
    require(abs(add(i*w for i, w in enumerate(b))/n - x*x/2) <= tolerance, "order two")
    require(b[0]*n <= 1 + tolerance and b[-1] >= -tolerance, "SSP range")
    require(all(a + tolerance >= c for a, c in zip(b, b[1:])), "SSP order")
    if x in (0, 1):
        require(all(abs(w-x/s) <= tolerance for w in b), "endpoint")


def reject(fn, x):
    try:
        fn(x)
    except ValueError:
        return
    raise AssertionError("bad certificate accepted")


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("certificates.json").read_text("utf-8"))
    last = data[-2]["n"]+1
    for s in range(2, last+1):
        for x in (F(0), F(1, 7), F(1, 2), F(7, 9), F(1)):
            check_values(exact_weights(s, x), s, x, 0)
    print(f"Exact RK checks: {5*(last-1)}")
    sizes = sorted(set(range(2, last+1)) | {128, 256, 1000, 4096})
    for s in sizes:
        for i in range(33):
            x = i/32
            check_values(spectral_weights(s, x), s, x, 1e-10)
    print(f"Spectral RK checks: {33*len(sizes)}, tolerance 1e-10")
    # Includes a polynomial positive at the two endpoints but negative inside.
    reject(nonnegative, [1, -8, 8])
    reject(upper, dict(data[0], upper=[[-1], [0], [0]]))
    reject(lower, dict(data[1], lower=[[1, 0, 1]]))
    reject(lower, dict(data[1], lower=[[1, 0, -1]]))
    print("Invalid certificates rejected: 4")
