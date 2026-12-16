"""Exhaust small label designs. Compute actual increments from directional failures."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product


def new_count(length, marks, p, t):
    """Row with two seeded ends, no marks at distance 0 or 1 from either."""
    alpha = 1-p
    powers = [p**j for j in range(length+2)]

    def miss(x, step, sign):
        # Inspect all eligible seed edges on this side, nearest first.
        border = x if sign == -1 else length-x
        candidates = (sign*(z-x) for z in marks)
        eligible = sorted(d for d in candidates if 0 < d < step)
        hit = sum((powers[d+1] * alpha**a for a, d in enumerate(eligible)), F(0))
        if border <= step:
            hit += powers[border]*alpha**len(eligible)
        return 1-hit

    def spine(x, step):
        assert step >= 1
        return 1-(alpha if x in marks else 1)*miss(x, step, -1)*miss(x, step, 1)

    # At these late times seeded endpoints and their leaves contribute zero.
    return sum(spine(x, t)-spine(x, t-1)
               + (0 if x in marks else p*(spine(x, t-1)-spine(x, t-2)))
               for x in range(1, length))


def design(p, g, h, m=2, b=2):
    w = 2
    while p**w > (1-p)/4:
        w += 1
    first = 4*w*g*h + 2
    length = 2*(first+m-1)+4
    eta = F(2, 3)*(1-p)**length*p**(length+1)
    columns = tuple(range(first, first+m))
    masks = tuple(combinations(range(2*m), b))
    arrays = tuple(product(masks, repeat=g))
    # One full array consists of m columns, each with a binary vector of 2g bits.
    words = [tuple(tuple(int(2*c+s in row) for row in rows for s in (0, 1))
                   for c in range(m)) for rows in arrays]

    @lru_cache(None)
    def row_score(r, label_bits, data):
        marks = {first+j//2 if j % 2 == 0 else length-first-j//2 for j in data}
        for j, bit in enumerate(label_bits):
            slot = 2*h*(2*r+j//h) + j % h + 1
            pos = w*slot + bit
            marks.add(pos if j < h else length-pos)
        assert len(marks) == b+2*h
        return tuple(new_count(length, marks, p, length-i+1) for i in columns)

    designs = 2**(2*g*h)
    bad = {}
    comparisons = repeated = 0
    best = None
    for bits in product((0, 1), repeat=2*g*h):
        scores = {}
        for word, rows in zip(words, arrays):
            values = [row_score(r, bits[2*h*r:2*h*(r+1)], row)
                      for r, row in enumerate(rows)]
            for c, inc in enumerate(zip(*values)):
                key = word[:c+1]
                total = sum(inc)
                if key in scores:
                    repeated += 1
                    assert total == scores[key]
                scores[key] = total
        # Evaluate all different columns with the same preceding data, counting
        # each alternative only once even if many suffixes can complete it.
        lists = {key: 1 for key in scores}
        for a, b_key in combinations(scores, 2):
            if a[:-1] != b_key[:-1]:
                continue
            d = sum(x != y for x, y in zip(a[-1], b_key[-1]))
            assert d > 0
            comparisons += 1
            near = 4*abs(scores[a]-scores[b_key]) <= eta
            bad[a, b_key, d] = bad.get((a, b_key, d), 0) + int(near)
            lists[a] += int(near)
            lists[b_key] += int(near)
        count = sum(lists[word[:c+1]] for word in words for c in range(m))
        best = count if best is None else min(best, count)
    assert all(number*2**(h*d) <= designs for (_, _, d), number in bad.items())
    assert best <= len(words)*m*(1+F(1, 2**h))**(2*g)
    assert repeated > 0 and len(bad) > 0
    return dict(p=str(p), rows=g, bits_per_side=h, edges_per_row=length, arrays=len(words),
                designs=designs, comparisons=comparisons, suffix_checks=repeated,
                near=sum(bad.values()), best_average_list=str(F(best, len(words)*m)))


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    return [design(F(1, 2), 2, 2), design(F(2, 3), 2, 1), design(F(1, 3), 1, 2)]
