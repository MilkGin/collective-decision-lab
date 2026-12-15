"""Finite certificates for the separated windows and the positive density example."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb


def separated(kind, h, groups, delta):
    # Use finite parameters to check strictness and integer rounding.
    # The theorem itself chooses its constants asymptotically.
    p, r, u = F(1, 2), 1, 24
    assert groups in (h-1, h) and 0 <= delta <= F(1, 2*(h+1))
    w = p*(1-delta)/h
    if kind == "arms":
        m, n = 32 * 2**u, 10**14
        q = j = 0
        per_group = 1+2*u*m
        # In each of 32 blocks, (1-x)^a <= 1/(1+ax) with a=2**u.
        failure = F(1, 2**32)
    else:
        m, n = 80, 10**7
        q = n//(2*h)
        j = q//(4*h) if groups == h else 0
        per_group = 1+u*(1+m)
        failure = u*(1-p*p)**m
    y = groups*per_group + (groups-1)*(4*u+3)
    rank = 0 if kind == "arms" else groups*(u*(m-1)+j)
    assert y+groups*j <= n and rank <= q
    gains = p*n/groups+p*(1-p)*j-(1+p)*y-p-n*failure
    assert gains > n*w
    choices = range(u//2, u-r, 2)
    windows = [choices[a*len(choices)//groups:(a+1)*len(choices)//groups]
               for a in range(groups)]
    assert all(len(s) >= 2 for s in windows)
    # In both constructions the ball about every possible mark has room
    # for 2r steps before a hub with exceptional incident edges.
    assert min(choices) > 2*r+1 and u-max(choices) > r
    layouts = list(product(*windows))
    for left, right in combinations(layouts, 2):
        k = next(a for a in range(groups) if left[a] != right[a])
        i = left[k]
        assert i < right[k]
        time = i+1 if kind == "arms" else 2*i+1
        assert time < 4*u+4
        for pos in (*right[k:], *left[k+1:]):
            earliest = pos+1 if kind == "arms" else 2*pos+1-2*bool(j)
            assert time < earliest
    return dict(kind=kind, H=h, groups=groups, delta=str(delta), n=n, rank=rank,
                width=str(w), guaranteed_excess_count_floor=int(gains-n*w),
                layouts=len(layouts), pairs=comb(len(layouts), 2))


def density():
    # Condition independently on root-to-leaf and u-to-leaf edge counts.
    # If either the central edge works or there is any complete detour,
    # u is reached and any leaf with either edge open is reached.
    total = 0
    states = 0
    for direct in (0, 1):
        for root_only in range(13):
            for second_only in range(13-root_only):
                for both in range(13-root_only-second_only):
                    count = (comb(12, root_only) * comb(12-root_only, second_only)
                             * comb(12-root_only-second_only, both))
                    connected = int(direct or both > 0)
                    total += count*(root_only+both+connected*(1+second_only))
                    states += count
    assert states == 2**25
    mean = F(total, 13*states)
    s = F(3, 4)
    assert mean == (1-s**12/2+12*(s-s**11/8))/13
    assert mean > F(19, 25) > s
    return dict(edge_states_by_multiplicity=states, mean=str(mean), width="19/25",
                rank=12, nonroots=13)


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    cases = [separated(kind, h, h-1, F(0)) for kind in ("arms", "chains") for h in (2, 3)]
    for h in (1, 2, 3):
        cases.extend([separated("chains", h, h, F(0)),
                      separated("arms", h, h, F(1, 2*(h+1)))])
    return {"separated": cases, "density": density()}
