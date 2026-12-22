"""Polynomial identities for the finite part of DENSE.md, by direct inclusion-exclusion."""
from collections import Counter
from math import comb


def star(n, d, singles=0, doubles=0):
    ans = Counter()
    ordinary = d-singles-doubles
    for i in range(singles+1):
        for j in range(doubles+1):
            for k in range(ordinary+1):
                l = i+j+k
                e = l*(d+n-3)-i-2*j-comb(l,2)
                ans[e] += (-1)**l*comb(singles,i)*comb(doubles,j)*comb(ordinary,k)
    return ans


def add(ans, source, weight, shift=0, q_power=0):
    """Add weight * p^shift * (1-p)^q_power * source."""
    assert shift >= 0
    for j in range(q_power+1):
        c = weight*(-1)**j*comb(q_power,j)
        for e,w in source.items():
            ans[shift+j+e] += c*w


def difference(n):
    # Direct stars with neighbour deficits.
    ans = Counter()
    m = n-1
    for weight,d,i,j in [(n-3,m,2,1),(2,m-1,1,0),(1,m-2,0,0),
                         (4-n,m,4,0),(-4,m-1,2,0)]:
        add(ans,star(n,d,i,j),weight)
    # Subtract formula (3) times f_(m-2). Z_j=(1-p)^j p^{j(2n-5)-C(j,2)}.
    f = [star(n,m-j) for j in range(5)]
    for j,c in enumerate((1,-2,1)):
        add(ans,f[j],-c)
    for row,j,c,t,inv_p in [
            (1,1,-4,0,0),(1,1,3-n,1,0),(2,1,6,0,1),
            (2,2,9-n,0,0),(2,2,2*(n-3),1,0),
            (3,3,2*(n-3)-4,0,0),(3,3,3-n,1,0),(3,2,-4,0,2),
            (4,4,4-n,0,0)]:
        add(ans,f[row],-c,j*(2*n-5)-comb(j,2)-t-inv_p,j+t)
    assert not any(ans.values()), n


def recurrence(n):
    f = [star(n,d) for d in range(n)]
    for d in range(n-1):
        ans = Counter()
        add(ans,f[d+1],-1)
        add(ans,f[d],-1,n-2+d)
        for j in range(d+1):
            add(ans,f[d-j],comb(d,j),j*(n+d-3)-comb(j,2),j)
        assert not any(ans.values()), (n,d)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    for n in (17,18,31,50):
        recurrence(n)
    print('Recurrence (2): all rows at 17, 18, 31 and 50 agree.')
    for n in range(17,500):
        difference(n)
    print('Difference (3): all 483 polynomial identities agree.')
