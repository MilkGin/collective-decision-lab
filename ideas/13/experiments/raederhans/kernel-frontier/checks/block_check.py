"""Numerical check for one homogeneous block and isolated vertices.

Reproduces only the two stationary values in NEXT.md. No global
optimization over heterogeneous kernels is attempted.
"""
from math import exp, factorial
from scipy.optimize import brentq


def mass(j, x):
    return exp(-x) * x**j / factorial(j)


def tail(j, x):
    return 1 - sum(mass(i, x) for i in range(j))


def stationary(k):
    # x times the logarithmic derivative of Q_(k-1) Q_k / x.
    def score(x):
        return x * sum(mass(j-1, x) / tail(j, x)
                       for j in (k-1, k)) - 1

    x = brentq(score, 0.1, 15.0)
    return x, x / tail(k-1, x)


if __name__ == "__main__":
    for k, expected in [(2, 2.63159128), (3, 4.53987697)]:
        x, degree = stationary(k)
        if abs(degree - expected) >= 5e-9:
            raise ValueError("stationary value mismatch")
        print(f"k={k} x={x:.10f} block mean={degree:.8f}")
