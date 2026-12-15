"""Replay independent finite certificates for the tree and deleted-edge bounds."""
from pathlib import Path
import json

from arithmetic import Q, fold, implication, parse, require, subst, terms

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name+".json")).read_text(encoding="utf-8"))


def recurrence(cert):
    """Check closure and the link from real child messages to Boolean corners."""
    for n, r in cert.items():
        fold(n, r)
    cavity = cert["cavity"]
    start, step = fold("cavity", cavity)
    # All state coordinates are jointly affine in the previous state and
    # separately affine in the new input. This is preserved by composition.
    for p in step.values():
        for word in p:
            require(sum(x in start for x in word) <= 1 and word.count("w") <= 1,
                    "non-affine recurrence")
    require(start == terms(dict(P="B", W="0", R="0", M="1", Y="1")), "wrong base")
    # At a corner, q=2^(-m), j=c-m is the number of zero nonseed inputs.
    # Track the product, W, number of ones z and indicator of all-zero inputs.
    for w in (0, 1):
        values = terms(dict(P="q", W="j*q/4", R="z", w=str(w)))
        zero = dict(P="q", W="(j+1)*q/4", R="z", Y="Y")
        one = dict(P="q/2", W="j*q/8", R="z+1", Y="0")
        for key, value in (one if w else zero).items():
            require(subst(step[key], values) == parse(value), f"corner {key}, w={w}")


def F(k):
    return 1-Q(1, 2**k)


def phi(c, j):
    if not 1 <= j <= c:
        return Q(0)
    return Q(1, 2) if j == 1 else Q(5, 8)


def bonus(c, j):
    return Q(1, 2**(j+1)) if j == c and j else Q(0)


def penalty(c):
    return (Q(0), Q(1, 4), Q(1, 2), Q(5, 8))[min(c, 3)]


def corners(cert):
    # G is constant for c>=3: j=2 realizes the universal 5/8 bound.
    for c in range(4):
        cap = max(phi(c, j)-bonus(c, j) for j in range(c+2))
        require(cap == penalty(c) and Q(c, 2)-cap >= Q(c, 4), "pair reserve")
        for k in range(c+1):
            change = F(k+1)+phi(c, k+1)-F(k)-phi(c, k)
            require(change <= Q(1, 2) or (change == 1 and not k and c), "new seed")
    # For k>=2 phi never increases, and the gain in F is at most 1/8.
    require(F(3)-F(2) == Q(1, 8), "successive gains")
    unit, cutoff = cert["unit"], cert["tails_at"]
    require(unit == 256 and cutoff == len(cert["slack"]) == 6, "wrong table")
    # For m>=6, b/2+3z/2 >= m/2 and G+f(m)/2+outflow <= 21/8.
    require(Q(cutoff, 2)-penalty(3)-Q(1, 2)-Q(3, 2) >= Q(1, 8), "large m")
    tested = 0
    for m, matrix in enumerate(cert["slack"]):
        require(len(matrix) == 2*(m+1), "missing (b,a)")
        for i, row in enumerate(matrix):
            b, a = divmod(i, 2)
            z = m-b
            last = max(m, 3, b+a)
            require(len(row) == last-m+1, "missing c")
            for c, claimed in enumerate(row, m):
                exact = (Q(b, 2)+F(b+a)+phi(c, b+a)+Q(3*z, 2)+Q(c-m, 4*2**m)
                         -penalty(c)-F(m)/2-(Q(1, 2) if a else 3*F(m)/2))
                margin = Q(1, 8) if c and (b+a or z) else 0
                require(exact*unit == claimed and exact >= margin, (a, b, c, z))
                tested += 1
            # From last on the two step functions have stabilized.
            require(last >= 3 and last >= b+a and Q(1, 4*2**m) > 0, "slope")
    return tested


def powers(cert):
    # For d=r/s, d >= -2 ln(x) / ln(8/5) iff (8/5)^r x^(2s) >= 1.
    costs = cert["root_costs_after_reserve"]
    require(len(costs) == 4, "missing root case")
    for b, raw in enumerate(costs):
        d = Q(raw)
        expected = Q(b, 2)+F(b)/2+phi(b, b)-(Q(b, 64) if b != 2 else 0)
        require(expected == d, "reserve")
        q = Q(8, 5)**d.numerator * (1-F(b)/2)**(2*d.denominator)
        require(q >= 1 and (q == 1) == (b in (0, 2)), "dyadic log")
    # At b>=4 the cost after reserve is increasing. The log is at most g(1).
    cap = cert["root_tail_upper"]
    require(cap == 3 and Q(8, 5)**cap > 4, "universal cap")
    require(2+F(4)/2+phi(4, 4)-Q(4, 64) > cap, "large b")
    # This base and the midpoint square in ledger cover dyadic w in [0,1].
    require(Q(8, 5)**79 * Q(3, 4)**128 > 1, "w=1")


def check():
    folds = read("folds")
    require(set(folds) == {"terminal-group", "cavity", "incidence", "natural-exponent"},
            "incomplete induction")
    recurrence(folds)
    table = read("corners")
    tested = corners(table)
    powers(table)
    counts = {}
    for name, expected in (("ledger", 18), ("quantitative", 15)):
        rows = read(name)
        require(len(rows) == expected, "incomplete "+name)
        for key, row in rows.items():
            implication(key, *row)
        counts[name] = len(rows)
    return dict(corners=tested, folds=len(folds),
                invariants=sum(len(x["invariants"]) for x in folds.values()),
                root_cases=5, **counts)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
