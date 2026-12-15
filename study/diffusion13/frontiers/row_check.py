"""Two-sided first disagreements, their limitations and signature spacing."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
import json

if __package__:
    from .comb_check import histogram, increments, subsets
else:
    from comb_check import histogram, increments, subsets


def prediction(R, marks, i):
    """Variable part of the row increment at R-i+1, as an integer polynomial."""
    t, k = R-i+1, len(marks)
    poly = Counter()

    def add(e, b):
        for j in range(b+1):
            poly[e+j] += (-1)**j * comb(b, j)

    for side in (marks, sorted(R-z for z in marks)):
        if i not in side:
            continue
        add(t+i, k)
        for rank, z in enumerate(side, start=1):
            if z >= i:
                break
            add(t+i-z+1, k-rank)
    return poly


def exhaustive():
    """Test every pair by comparing residuals to one reference per class."""
    result = Counter()
    for R in range(8, 14):
        reference = {}
        for marks in subsets(range(2, R-1)):
            result["rows"] += 1
            curve = increments(R+1, (0, R), marks)
            for i in range(2, (R-4)//2+1):
                prefix = tuple(z for z in marks if z < i or R-z < i)
                key = (i, len(marks), prefix)
                current = (int(i in marks), int(R-i in marks))
                residual = curve[R-i+1].copy()
                residual.subtract(prediction(R, marks, i))
                if key not in reference:
                    reference[key] = residual, Counter()
                expected, counts = reference[key]
                assert residual == expected, (R, i, marks, expected, residual)
                for other, count in counts.items():
                    changes = sum(x != y for x, y in zip(current, other))
                    result[f"pairs_changing_{changes}_sides"] += count
                    if changes == 2 and sum(current) == 1:
                        result["opposite_swap_pairs"] += count
                counts[current] += 1
                result["row_columns"] += 1
        result["prefix_classes"] += len(reference)
    assert result["opposite_swap_pairs"] > 0
    return dict(result)


def difference(a, b):
    diff = a.copy()
    diff.subtract(b)
    return {e: c for e, c in diff.items() if c}


def witnesses():
    # Allowing position 1 changes which sources can tie the endpoint.
    R, i, a, b = 8, 2, (1, 2), (1, 6)
    t = R-i+1
    assert histogram(R+1, (0, R), a, 1) == histogram(R+1, (0, R), b, 1)
    actual = difference(increments(R+1, (0, R), a)[t], increments(R+1, (0, R), b)[t])
    predicted = difference(prediction(R, a, i), prediction(R, b, i))
    assert actual == {7: 2, 8: -3, 9: 1}
    assert predicted == {9: 1, 10: -1}

    # Even in range the signed contributions can cancel at an exceptional p.
    R, i, a, b = 14, 5, (2, 3, 5, 10), (2, 3, 9, 10)
    t = R-i+1
    assert histogram(R+1, (0, R), a, 1) == histogram(R+1, (0, R), b, 1)
    x, y = increments(R+1, (0, R), a), increments(R+1, (0, R), b)
    delta = difference(x[t], y[t])
    assert delta == difference(prediction(R, a, i), prediction(R, b, i))
    # p^12 (1-p)^2 [(1-p)p^2+2p-1]. A lower increment separates at the root.
    factor = (-1, 2, 1, -1)
    product = Counter()
    for e, c in enumerate(factor, 12):
        for j, m in enumerate((1, -2, 1)):
            product[e+j] += c*m
    assert delta == product
    assert difference(x[2], y[2]) == {3: 2, 4: -1}

    def cubic(p):
        return sum(c*p**j for j, c in enumerate(factor))

    assert cubic(Fraction(2, 5)) < 0 < cubic(Fraction(1, 2))

    def terms(poly):
        return [[e, c] for e, c in sorted(poly.items())]

    return dict(position_one=dict(actual=terms(actual), predicted=terms(predicted)),
                opposite_swap=dict(step_10=terms(delta), step_2=terms(difference(x[2], y[2])),
                                   root_interval=["2/5", "1/2"]))


def switches(p, size):
    """Check S_i/p^i on every prefix of 'size' bits and every conditioning class."""
    alpha = 1-p
    width = 2
    while p**width > Fraction(1, 4):
        width += 1
    positions = range(2, size+2)
    starts = range(2, size+1, width)
    singles = sorted(set(positions) - set(starts) - {j+1 for j in starts})
    coefficients = {(j, a): p**(1-j) / alpha**a for j in positions for a in range(1, j)}
    groups = defaultdict(list)
    for marks in subsets(positions):
        totals = tuple(int(j in marks) + int(j+1 in marks) for j in starts)
        fixed = tuple(j for j in singles if j in marks)
        value = 1 + sum(coefficients[z, rank] for rank, z in enumerate(marks, 1))
        groups[totals, fixed].append(value)
    comparisons = 0
    for (totals, fixed), values in groups.items():
        assert len(values) == 2**totals.count(1)
        values.sort()
        for lo, hi in zip(values, values[1:]):
            assert hi - lo >= Fraction(2, 3)
            comparisons += 1
    # Each class contributes one pattern's mass at most to any interval of
    # width 1/2. Every pattern in that class has the same number of ones.
    for rho in (Fraction(1, 2), Fraction(1, 3)):
        weights = [rho**k * (1-rho)**(size-k) for k in range(size+1)]
        bound = sum(weights[sum(totals)+len(fixed)] for totals, fixed in groups)
        assert bound == (1-rho*(1-rho))**len(starts)
    return dict(p=str(p), width=width, bits=size, pairs=len(starts),
                classes=len(groups), adjacent_comparisons=comparisons)


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    return {"R8_to_13": exhaustive(), "witnesses": witnesses(),
            "switches": [switches(Fraction(a, b), size)
                         for a, b, size in [(1, 2, 10), (2, 3, 12), (4, 5, 13)]]}


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
