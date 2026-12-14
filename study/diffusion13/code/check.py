"""Finite adversarial checks for "The bit complexity of diffusion curves on trees".
Python >=3.10. No network calls, external packages or random choices.
All curve comparisons, including collision tests, use integers or fractions.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import prod, comb
from pathlib import Path
import csv, json

ps=((1,3),(1,2),(4,5))
here=Path(__file__).resolve().parent.parent
out=here/'results'
out.mkdir(exist_ok=True)

def save_csv(name,rows):
    with (out/name).open('w',encoding='utf-8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def add(G,u):
    v=len(G)
    G.append([u])
    G[u].append(v)
    return v

def path(G,u,m):
    for _ in range(m): u=add(G,u)
    return u

def line(n):
    G=[[]]
    path(G,0,n-1)
    return G

def comb_tree(n):
    G=line(n)
    for u in range(n): add(G,u)
    return G

def word(G,S,u,previous,t):
    return (int(u in S),tuple(sorted(word(G,S,v,u,t-1) for v in G[u] if v!=previous)) if t else ())

def summary(G,S,r):
    # No degrees at the external boundary. These are induced rooted balls.
    return tuple(sorted(Counter(word(G,S,u,-1,r) for u in range(len(G))).items()))

class Engine:
    """Directed messages for a tree. A message is a no-arrival probability
    including the last edge, scaled by b**size of the sending component.
    Each time step uses only messages from the preceding time.
    """
    def __init__(self,G,a,b):
        self.G=G;self.a=a;self.b=b
        n=len(G)
        order=[0];parent=[-1]*n
        for u in order:
            for v in G[u]:
                if v!=parent[u]:
                    parent[v]=u
                    order.append(v)
        assert len(order)==n
        sz=[1]*n
        for v in order[:0:-1]:
            sz[parent[v]]+=sz[v]
        base=[b**k for k in range(n+1)]
        half={(u,v):i for i,(u,v) in enumerate((u,v) for u in range(n) for v in G[u])}
        init=[0]*len(half)
        updates=[]
        all_neighbors=[]
        for u in range(n):
            all_neighbors.append(tuple(half[v,u] for v in G[u]))
            for v in G[u]:
                s=sz[u] if parent[u]==v else n-sz[v]
                idx=half[u,v]
                init[idx]=base[s]
                updates.append((idx,u,(b-a)*base[s-1],tuple(half[w,u] for w in G[u] if w!=v)))
        self.init=init;self.updates=updates
        self.nei=all_neighbors
        self.den=base[n-1]
        self.n=n
    def curve(self,S,T=None):
        if T is None:T=self.n-1
        hit=[i in S for i in range(self.n)]
        plain=[v for i,v in enumerate(self.nei) if not hit[i]]
        a=self.a
        active=[(i,k,z) for i,u,k,z in self.updates if not hit[u]]
        hold=self.init.copy()
        for i,u,k,z in self.updates:
            if hit[u]: hold[i]=k
        msgs=self.init
        total=self.den*self.n
        Y=[len(S)*self.den]
        for t in range(1,T+1):
            nxt=hold.copy()
            for i,k,z in active:
                x=a
                for j in z:x*=msgs[j]
                nxt[i]=k+x
            if msgs==nxt:
                Y += [Y[-1]]*(T+1-t)
                break
            msgs=nxt
            covered=total
            for z in plain:
                x=1
                for j in z:x*=msgs[j]
                covered-=x
            Y.append(covered)
        return tuple(Y)

def tiny_trees(last):
    trees=[[[]]]
    for n in range(2,last+1):
        grown={}
        for g in trees:
            for u in range(len(g)):
                G=[ns.copy() for ns in g]
                add(G,u)
                key=min(word(G,(),v,-1,n) for v in range(n))
                grown[key]=G
        trees=list(grown.values())
        yield trees

def direct(G,engines):
    # Independent: enumerate every open subgraph. Compute backward reachable
    # sets for every endpoint and horizon, then count hits for each seed mask.
    n=len(G)
    edges=[(i,j) for i in range(n) for j in G[i] if i<j]
    cache=defaultdict(Counter)
    for mask in range(1<<len(edges)):
        reach=[1<<i for i in range(n)]
        opened=[e for j,e in enumerate(edges) if mask>>j&1]
        for t in range(n):
            for R in reach:cache[(t,R)][len(opened)]+=1
            old=reach.copy()
            for i,j in opened:
                reach[i]|=old[j]
                reach[j]|=old[i]
    for E in engines:
        weighted=[Counter() for _ in range(n)]
        for (t,R),c in cache.items():
            weighted[t][R]=sum(m*E.a**e*(E.b-E.a)**(n-1-e) for e,m in c.items())
        for mask in range(1<<n):
            S={i for i in range(n) if mask>>i&1}
            expected=tuple(sum(v for R,v in row.items() if R&mask) for row in weighted)
            C=E.curve(S)
            assert C==expected,(G,S,E.a,E.b,C,expected)
            # Every two seedings with the same radius-r summary agree through r.
            yield E.a,E.b,S,C

def tiny():
    counts=[];cases=0;states=0
    for i,trees in enumerate(tiny_trees(8),2):
        counts.append(len(trees))
        for G in trees:
            engines=[Engine(G,*p) for p in ps]
            seen={}
            for a,b,S,C in direct(G,engines):
                cases+=1;states+=1<<(i-1)
                for r in [1,2]:
                    key=a,b,r,summary(G,S,r)
                    assert seen.setdefault(key,C[:r+1])==C[:r+1]
    assert counts==[1,1,2,3,6,11,23]
    return dict(nonisomorphic_tree_counts_n2_to_8=counts,curve_checks=cases,layout_probability_edge_states=states)

def branch(m,j,r=1):
    # Root 0 is a forced seed. A diameter from 0 to endpoint contains
    # the junction. Its offshoot is an H-site comb.
    w=2*r+2
    first=2*r+1
    H=first+(m-1)*w+1+2*r
    A=H+2
    B=A+j
    G=line(A+B+1)
    v=A
    leaves=[]
    for k in range(H):
        v=add(G,v)
        leaves.append(add(G,v))
    S={}
    for mask in range(1<<m):
        indices=tuple(first+i*w+((mask>>i)&1) for i in range(m))
        S[mask]=(frozenset([0]+[leaves[z-1] for z in indices]),indices)
    return G,A+B,S

def join(parts):
    G=[];roots=[]
    for g in parts:
        root=len(G)
        roots.append(root)
        G.extend([[v+root for v in ns] for ns in g])
        if root:
            G[roots[-2]].append(root)
            G[root].append(roots[-2])
    return G,roots

def clock_tests():
    rows=[]
    for m,r in [(2,1),(3,1),(4,1),(3,2)]:
        parts=[branch(m,j,r) for j in range(m)]
        G,roots=join([g for g,d,s in parts])
        assert max(map(len,G))<=3
        ref=None
        def layout(ms):
            return {v+roots[j] for j,q in enumerate(ms) for v in parts[j][2][q][0]}
        # Exhaust all full summaries through 9 bits. For 16 bits check every
        # single-block replacement and a family of simultaneous replacements.
        patterns=list(product(range(1<<m),repeat=m)) if m<=3 else [tuple(q if i==j else 0 for j in range(m)) for i in range(m) for q in range(1<<m)]+[(q,)*m for q in range(1<<m)]
        patterns=sorted(set(patterns))
        for ms in patterns:
            sig=summary(G,layout(ms),r)
            if ref is None:ref=sig
            assert sig==ref
        for a,b in ps:
            p=F(a,b)
            top=max(x[1] for x in parts)
            base=b**(len(G)-1)
            columns=[];mindiff=None
            for g,d,slots in parts:
                E=Engine(g,a,b)
                table={}
                terms=[]
                for q,(S,indices) in slots.items():
                    C=E.curve(S,top)
                    assert C[d:]==(C[d],)*(top-d+1)
                    Q=1-sum(p**(z+1)*(1-p)**i for i,z in enumerate(indices))
                    terminal=F(C[d]-C[d-1],E.den)
                    assert terminal==p**d*Q
                    terms.append(terminal)
                    table[q]=tuple((base//E.den)*x for x in C)
                assert len(set(terms))==len(terms)
                diff=min(abs(x-y) for x,y in combinations(terms,2))
                mindiff=diff if mindiff is None else min(diff,mindiff)
                columns.append(table)
            # Injectivity check using full tuples: use exact integer counts at the m final times.
            projected=set()
            for ms in product(range(1<<m),repeat=m):
                z=tuple(sum(columns[j][q][d]-columns[j][q][d-1] for j,q in enumerate(ms)) for _,d,_ in parts)
                projected.add(z)
            assert len(projected)==1<<(m*m)
            full=Engine(G,a,b)
            combined_checks=sorted(set(patterns[::max(1,len(patterns)//12)]+[patterns[-1]]))
            for ms in combined_checks:
                C=full.curve(layout(ms),top)
                assert C==tuple(sum(columns[j][q][t] for j,q in enumerate(ms)) for t in range(top+1))
            # diameter condition: epsilon < min_terminal_gap/(4N).
            rows.append(dict(bits=m*m,r=r,N=len(G),p=str(p),rooted_histograms_checked=len(patterns),distinct_histograms_in_sample=1,projected_curves=len(projected),joined_tree_checks=len(combined_checks),strict_eps_threshold=str(mindiff/(4*len(G))),threshold_float='%.7e'%float(mindiff/(4*len(G)))))
    save_csv('subcubic.csv',rows)
    return dict(rows=len(rows),distinct_curve_tests=sum(d['projected_curves'] for d in rows))

def spine_key(n,S):
    B=sorted(x for x in S if x<n)
    leaves=sorted(x-n for x in S if x>=n)
    base=(len(B),tuple(sorted(v-u-1 for u,v in zip(B,B[1:]))),(B[0],n-1-B[-1]) if B else (),tuple(leaves))
    near=set()
    for i in leaves:
        for vals,f in [([v for v in B if v<=i],max),([v for v in B if v>=i],min)]:
            if vals:near.add(f(vals))
    return base,tuple(sorted(near))

def coarser_collision():
    # Deliberately remove bracket positions but retain the actual local summary.
    for n in range(5,13):
        g=comb_tree(n)
        E=Engine(g,1,2)
        for k in range(1,3):
            for leaves in combinations(range(n,2*n),k):
                seen={}
                for mask in range(1,1<<n):
                    S=frozenset(list(leaves)+[i for i in range(n) if mask>>i&1])
                    key=(spine_key(n,S)[0],summary(g,S,1))
                    if key not in seen:seen[key]=S;continue
                    V=seen[key];A=E.curve(S);B=E.curve(V)
                    if A!=B:
                        t=next(t for t in range(1,len(A)) if A[t]!=B[t])
                        return dict(n=n,p='1/2',r=1,leaf_positions=[x-n+1 for x in leaves],
                         spine_A=sorted(x+1 for x in S if x<n),spine_B=sorted(x+1 for x in V if x<n),
                         first_difference=t,F_A=str(F(A[t],2*n*E.den)),F_B=str(F(B[t],2*n*E.den)))
    raise AssertionError('Expected the coarser statistic to fail')

def comb_tests():
    grouped=matched=recovered=0
    for n in range(2,9):
        g=comb_tree(n);groups={}
        engines=[Engine(g,*p) for p in ps]
        for mask in range(1<<(2*n)):
            S=frozenset(i for i in range(2*n) if mask>>i&1)
            key=spine_key(n,S)
            grouped+=1
            if key not in groups:
                groups[key]=S,None
                continue
            V,C=groups[key]
            if C is None:
                C=tuple(e.curve(V,n+1) for e in engines)
                groups[key]=V,C
            assert tuple(e.curve(S,n+1) for e in engines)==C
            matched+=1
    for n in [5,6,11,12,19,20]:
        h=n//2;L=n-h
        for a,b in ps:
            E=Engine(comb_tree(n),a,b)
            p=F(a,b)
            for mask in range(1<<h):
                S={n+i for i in range(h) if mask>>i&1}
                C=E.curve(S,n+1)
                A=[F(0)]*(n+2)
                for d in range(h,0,-1):
                    t=L+1+d
                    # Reindex the suffix convolution by distance from the interface.
                    v=F(C[t]-C[t-1],E.den)
                    for s in range(1,L+1):
                        v-=(1 if s==1 else 2)*p**s*A[t-s]
                    A[d]=v/p**(L+1)
                    assert A[d]>=0
                assert {n+h-d for d in range(1,h+1) if A[d]}==S
                recovered+=1
    return dict(grouped=grouped,nonrepresentatives=matched,triangular_decodes=recovered,failed_simplification=coarser_collision())

def path_tests():
    cases=0
    for r in [1,2]:
        t0=2*r+2
        for a,b in ps:
            curves=[];ref=None;E=None
            for w in product(range(3),repeat=3):
                u=0;S={u}
                for k,c in enumerate(w,t0):
                    for j in range(2):
                        for gap in ((k-2,k) if j<c else (k-1,k-1)):
                            u+=gap+1;S.add(u)
                if E is None:E=Engine(line(u+1),a,b)
                sig=summary(E.G,S,r)
                if ref is None:ref=sig
                assert sig==ref
                curves.append((w,E.curve(S,t0+3)))
            for (w,C),(z,B) in combinations(curves,2):
                k=max(i for i in range(len(w)) if w[i]!=z[i])+t0
                val=F(C[k]-C[k-1]-B[k]+B[k-1],E.den)
                p=F(a,b)
                assert val==2*p**k*(1-p)*(w[k-t0]-z[k-t0])
                cases+=1
    return dict(pairs=cases)

def fan_tests():
    # A deliberately small shared-prefix instance. No asymptotic hypotheses
    # are invoked. The direct calculation retains every vertex including arms.
    rows=[]
    for a,b,c in [(1,32,4),(2,10,2)]:
        s=3
        G=[[]]
        def expand(f,z):
            return [add(G,u) for u in f for _ in range(z)]
        tgt,src=[0],[0]
        for i in range(a):
            tgt=expand(tgt,b);src=expand(src,c)
        M=len(src)
        slots=[]
        for u in src:
            slots.append([u])
            for _ in range(4*s):slots[-1].append(add(G,slots[-1][-1]))
        labels=list(combinations(range(1,M+s+1),s))
        for numerator,denominator in [(1,2),(2,3)]:
            p=F(numerator,denominator)
            E=Engine(G,numerator,denominator)
            res=[];ref=None
            for inds in labels:
                marks=[]
                for j,(u,v) in enumerate(zip((0,)+inds,inds+(M+s+1,))):
                    marks.extend([s+j if j<s else 3*s]*(v-u-1))
                S={z[t] for t,z in zip(marks,slots)}
                local=summary(G,S,1)
                if ref is None:ref=local
                assert ref==local
                C=E.curve(S,2*a+2*s)
                # Tree-specific c-ary recursion for the hub only, compared alongside
                # the full coverage evaluated using the general engine.
                def hub(t):
                    Q=[p**z if z+a<=t else F(0) for z in marks]
                    for _ in range(a):
                        Q=[1-prod(1-p*x for x in Q[i:i+c]) for i in range(0,len(Q),c)]
                    return Q[0]
                H=[hub(t) for t in range(2*a+2*s+1)]
                res.append((marks,C,H))
            gap=F(1)
            for (x,C,h),(y,B,k) in combinations(res,2):
                # Compare the very first unequal hub arrival distribution.
                j=next(t for t in range(s,2*s) if x.count(t)!=y.count(t))
                assert all(h[t]==k[t] for t in range(a+j))
                assert (h[a+j]-k[a+j])*(x.count(j)-y.count(j))>0
                delta=max(abs(u-v) for u,v in zip(h,k))
                t0=next(t for t in range(a+s,a+2*s) if abs(h[t]-k[t])==delta)
                contribution=sum((b*p)**i*(h[t0+a-i]-k[t0+a-i]) for i in range(1,a+1))
                assert abs(contribution)>=(b*p)**a*delta/2
                gap=min(gap,max(abs(u-v) for u,v in zip(C,B))*F(1,E.den*len(G)))
            rows.append(dict(height=a,targets=len(tgt),source_arms=M,N=len(G),p=str(p),
                             layouts=len(res),pairs_checked=comb(len(res),2),summary_count=1,
                             min_full_curve_distance=str(gap)))
            assert gap>0
    save_csv('fans.csv',rows)
    return rows

def fan_certificate():
    # A separate explicit family for fixed tolerance. Use only the analytic
    # inequalities (1-1/M)^M <= 1/2 and 2*epsilon < gap.
    rows=[]
    for m in (1,2,3,4,5,6,7,8):
        q=1<<m

        # p=1/2. q different signal distances d=3,...,q+2.
        # M arms of length q+5. Each arm has one seed at distance d.
        M=1<<(q+2)
        targets=16*M*(q+5)
        N=1+M*(q+5)+targets
        # At time d+1 the earlier placement activates >=1/4 of targets.
        # All nodes outside the targets are charged adversely.
        sep=F(targets-4*(N-targets),4*N)
        assert sep>F(1,8)
        rows.append(dict(q=q,bits=m,N=str(N),max_degree=str(M+targets),gap_lower_bound=str(sep),
                         gap_floor='1/8',epsilon='1/16'))
    save_csv('fixed_tolerance.csv',rows)
    return len(rows)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Checks require Python assertions, remove -O.')
    results={}
    for f in [tiny,path_tests,comb_tests,clock_tests,fan_tests,fan_certificate]:
        results[f.__name__]=f()
        print(f.__name__,results[f.__name__],flush=True)
    (out/'checks.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n',encoding='utf-8')
