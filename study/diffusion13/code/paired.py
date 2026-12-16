"""Two layouts per permutation array, with a common shift of the label sites.
The checker uses smaller positions than in the asymptotic proof. Python 3.10+.
"""
from check import Engine, comb_tree, summary, ps, out, save_csv
from itertools import permutations, product, combinations
from fractions import Fraction as F



def paired(g,h,b,w):
    # g groups, h-bit row labels, b successive batches of 2**h columns.
    # Coordinates are measured on one interval with seeded endpoints 0 and R.
    u=2**h
    x=[[w*((2*(g-1-a)+1)*h-l) for l in range(h)] for a in range(g)]
    def bit(j,l):return (j>>l)&1
    c=[x[0][0]+w*(i+1) for i in range(u*b)]
    R=3*c[-1]+6
    blocks=list(product(permutations(range(u)),repeat=b))
    G=comb_tree(R+1)
    def S(a,j,k,e):
        # k assigns one row label to each column within the group.
        perm=blocks[k]
        idx=[x[a][l]+bit(j,l)+e for l in range(h)]
        idx+=[c[t*u+row.index(j)] for t,row in enumerate(perm)]
        return {0,R}|{R+1+i for i in idx}
    # All variations agree as rooted marked neighborhoods, checked on each interval.
    nrow=g*u
    assert len({summary(G,S(a,j,k,e),1) for a,j,k,e in
                product(range(g),range(u),range(len(blocks)),range(2))})==1
    n=1+nrow*R
    full=comb_tree(n)
    def seeds(state,e):
        q={t*R for t in range(nrow+1)}
        for a,k in enumerate(state):
            for j in range(u):
                for v in S(a,j,k,e)-{0,R}:
                    q.add(n+(a*u+j)*R+v-(R+1))
        return q
    states=list(product(range(len(blocks)),repeat=g))
    if len(states)<=32:
        assert len({summary(full,seeds(state,e),1) for state in states for e in range(2)})==1
    # Test each state in each interval directly. The late counts for disjoint
    # intervals add, since the common boundary vertices are time-zero seeds.
    rows=[]
    for A,B in ps:
        p=F(A,B);alpha=1-p
        E=Engine(G,A,B)
        def late(eng,q):
            v=eng.curve(q,R+1-c[0])
            return tuple(F(v[R+1-i]-v[R-i],eng.den) for i in c)
        table={}
        for a,k,e in product(range(g),range(len(blocks)),range(2)):
            z=[late(E,S(a,j,k,e)) for j in range(u)]
            table[a,k,e]=tuple(map(sum,zip(*z)))
        obs={}
        for state in states:
            for e in range(2):
                obs[state,e]=tuple(map(sum,zip(*(table[a,k,e] for a,k in enumerate(state)))))
        # Independently recalculate at least two complete comb layouts per p.
        direct=0
        if n<=700:
            EG=Engine(full,A,B)
            for state,e in product([states[0],states[-1]],range(2)):
                assert late(EG,seeds(state,e))==obs[state,e]
                direct+=1
        seen=0;gap=None
        for U,V in combinations(states,2):
            z=next(i for i in range(u*b) if any(
                blocks[U[a]][i//u][i%u]!=blocks[V[a]][i//u][i%u] for a in range(g)))
            t=R+1-c[z]
            dt=[]
            for e in range(2):
                for i in range(z):assert obs[U,e][i]==obs[V,e][i]
                dt.append(obs[U,e][z]-obs[V,e][z])
            expected=F(0)
            for a in range(g):
                j=blocks[U[a]][z//u][z%u]
                k=blocks[V[a]][z//u][z%u]
                for l in range(h):
                    expected+=(bit(j,l)-bit(k,l))*alpha**l*p**(c[z]-x[a][l]+1)
            expected*=p**t*(1/p-1)**2*alpha**b
            assert dt[1]-dt[0]==expected and expected!=0,(p,U,V,x,c,z,dt,expected)
            s=abs(expected)
            gap=s if gap is None else min(gap,s)
            seen+=1
        rows.append(dict(p=str(p),groups=g,label_bits=h,batches=b,spacing=w,spine=n,
                         choices=len(states),pairs_checked=seen,joined_checks=direct,min_shifted_difference=str(gap)))
    return rows

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled.')
    rows=[]
    for example in [(1,1,3,5),(2,1,2,5),(1,2,1,5),(3,1,2,5),(2,2,1,5)]:
        part=paired(*example)
        print(example,part[0]['choices'],part[0]['pairs_checked'],flush=True)
        rows+=part
    save_csv('paired.csv',rows)
    print('total',sum(row['pairs_checked'] for row in rows))
