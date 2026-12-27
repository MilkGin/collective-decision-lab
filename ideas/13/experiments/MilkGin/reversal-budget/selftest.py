# -*- coding: utf-8 -*-
"""自检变号计数：对若干已知多项式核对 sign_changes_above_one。"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_k_enum as R


def mul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += Fr(x) * Fr(y)
    return out


def check(name, poly, expect):
    got = R.sign_changes_above_one(poly)
    print(f"{name:42s} -> {got} (expect {expect})")
    assert got == expect, name


if __name__ == "__main__":
    l1 = [-1, 1]
    check("(L-1)^2", mul(l1, l1), 0)
    check("(L-1)^2(L-2)(L-3)(L-4)", mul(mul(mul(l1, l1), [-2, 1]), mul([-3, 1], [-4, 1])), 3)
    check("(L-1)^3(L^2-5L+5)  [PR12 47边]", mul(mul(l1, mul(l1, l1)), [5, -5, 1]), 2)
    check("(L-1)^2(L^2-5L+5)", mul(mul(l1, l1), [5, -5, 1]), 2)
    check("L-2", [-2, 1], 1)
    check("2-L", [2, -1], 1)
    check("L-1", [-1, 1], 0)
    check("L^2-1", [-1, 0, 1], 0)
    check("L^2-2L+1", [1, -2, 1], 0)
    check("(L-1)^2(L+1)", mul(mul(l1, l1), [1, 1]), 0)
    check("zero", [0], 0)
    print("self-test OK")