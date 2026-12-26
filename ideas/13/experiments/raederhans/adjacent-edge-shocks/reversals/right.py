"""Exact rational checks for the explicit right endpoint. See RIGHT.md."""
from fractions import Fraction as Q
from math import comb

X = Q(1,20)
BETA = Q(7,25)


def reference(n):
    return (1-X)**n * (X/4)**((n-2)//2)


def bounds(n):
    # Matching counts for the line graph of a 2-cut. Take 2(n-3)
    # retained edges in rows of lengths d and 2(n-3)-d.
    q = X/n
    f = [Q(1), 2*X]
    for i in range(2,n-1):
        f.append(2*X*f[-1]+(i-1)*q*f[-2])
    pair = max(sum(comb(d,j)*q**j*f[d-j]*f[2*(n-3)-d-j] for j in range(d+1))
               for d in (n-4,n-3))
    others = sum(2*comb(n,k)*(2*X)**((k*(n-k)-2)//2) for k in range(3,n//2+1))
    return (n*(n-1)*pair+others)/reference(n)


def tail(n):
    pair = n**2*BETA**(2*n-6)
    others = 2**(n+1)*(2*X)**((3*n-11)//2)
    return (pair+others)/reference(n)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    table = {n:bounds(n) for n in range(17,56)}
    assert max(table.values()) < Q(1,100)
    print('17..55: maximum relative cut bound at', max(table,key=table.get))
    assert 2*X*BETA+X < BETA**2 and 2*X < BETA
    assert max(tail(56),tail(57)) < Q(1,100)
    rise = (1-X)**2*(X/4)
    assert max(Q(58,56)**2*BETA**4,4*(2*X)**3) < rise
    assert Q(1,15)+Q(224,1000)+(2+Q(136,100))*X < Q(46,100)
    assert 1-2*Q(46,100)-Q(1,100)*(1+2*Q(46,100)) > Q(3,50)
    print('Tail ratios and uniform margins passed.')
