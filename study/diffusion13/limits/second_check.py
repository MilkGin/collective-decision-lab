"""Finite second-term construction. Exact cavity counts and triangle controls."""
from fractions import Fraction as F
from itertools import product
import json

from construction_check import cavity, evaluate


def shared(m, ell, padding):
    tree = [[] for _ in range(7)]

    def edge(i, j):
        tree[i].append(j)
        tree[j].append(i)

    def add(i):
        j = len(tree)
        tree.append([])
        edge(i, j)
        return j

    for i in range(6):
        edge(i, i+1)
    a, b = set(), set()
    for hub, seeds in ((0, a), (6, b)):
        for _ in range(m):
            parent = add(hub)
            seeds.update((add(parent), add(parent)))
    for _ in range(ell):
        v = add(6)
        a.add(v)
        b.add(v)
    for _ in range(padding):
        add(0)
    fail, _ = evaluate(tree, a, b, 4)
    a3, a4 = cavity(tree, a, 4)
    b3, b4 = cavity(tree, b, 4)
    assert a3[0] == fail == F(5, 8)**m
    assert a3[6] == F(1, 2)**ell and b3[0] == 1
    # Ignore the two hubs and their connecting path. Own-branch parent is
    # reached at rate 7/8 minus (1/8) times the failure of other inputs.
    deficit = F(len(tree)-7, 2) - sum(b4[7:]) + sum(a4[7:])
    expected = (2*m + F(ell, 2) + F(m, 2**ell)
                + F(m, 8)*F(5, 8)**(m-1)*(1-F(1, 2)**ell)
                + F(padding, 2)*fail)
    assert deficit == expected
    return len(tree)


def check():
    if not __debug__:
        raise RuntimeError("Assertions required.")
    sizes = []
    for m in (1, 2, 3, 4, 7, 16, 32, 128):
        for ell in sorted({0, 1, (m-1).bit_length(), 5}):
            for padding in (0, 11):
                sizes.append(shared(m, ell, padding))
    gain = 0
    for left, right, across in product((0, 1), repeat=3):
        gain += (left or (right and across)) + (right or (left and across)) - left - right
    assert F(gain, 8) == F(1, 4)
    return dict(shared_seed_trees=len(sizes), max_vertices=max(sizes),
                triangle_states=8, extra_per_triangle_given_timely_hub="1/4")


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
