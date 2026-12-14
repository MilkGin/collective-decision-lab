"""Shared-prefix check for Lemma 8 without the directed branch recursion."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement


def hub(times, s, p):
    # Two pairs of arms. Each pair shares its first edge, then each arm
    # contributes one private edge and its full extension to the mark.
    increments = Counter()
    for count in range(1, 5):
        for subset in combinations(range(4), count):
            trunk = len({j//2 for j in subset})
            size = trunk + sum(1+times[j] for j in subset)
            t = 2+max(times[j] for j in subset)
            increments[t] += (-1)**(1+count) * p**size
    return [sum((v for k,v in increments.items() if k <= t), F(0))
            for t in range(2+s, 3+2*s)]


def check(s, p, branching):
    assert 4*p**s <= F(1,4) and branching*p >= 4
    data = []
    for times in combinations_with_replacement([*range(s,2*s), 3*s], 4):
        data.append((times, hub(times, s, p)))
    n = 0
    for (x,f), (y,g) in combinations(data, 2):
        j = next(z for z in range(s,2*s) if x.count(z) != y.count(z))
        change = x.count(j)-y.count(j)
        d = [v-w for v,w in zip(f,g)]
        assert not any(d[:j-s])
        assert change*d[j-s] > 0
        assert abs(d[j-s]) >= abs(change)*p**(j+2)*F(3,4)
        i = max(range(s+1), key=lambda k: abs(d[k]))
        # At t0+2 read the two target levels together. The last entry
        # persists for at least one step because s >= 4.
        bp = branching*p
        levels = bp**2*d[i] + bp*d[min(i+1,s)]
        assert abs(levels) >= bp**2*abs(d[i])/2
        n += 1
    return dict(s=s, p=str(p), layouts=len(data), pairs=n)


def run():
    p = F(1,2)
    together = hub((4,4,12,12), 4, p)[0]
    split = hub((4,12,4,12), 4, p)[0]
    assert together == 2*p**6-p**11 < split == 1-(1-p**6)**2
    return dict(shared=str(together), separate=str(split),
                cases=[check(4, p, 8), check(7, F(2,3), 6)])
