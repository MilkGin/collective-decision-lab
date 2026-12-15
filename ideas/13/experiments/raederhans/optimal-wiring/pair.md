# Exact adjacent biregular optima from two message prices

Fix $0<p<1$, write $r=1-p$, and let $G$ range over finite connected loopless undirected networks with one root, $m\ge1$ nonroots and $e\le(1+\rho)m$ edges. Only root edges may have multiplicity. Each edge opens independently with probability $p$. Let $M_p(\rho)$ be the supremum of the mean probability of root connection over nonroots.

## Theorem

For $d\ge3$ integral, put $D=d+1$, $\rho_*=dD/(d+D)-1$. Let $(x,y)$ be the least solution in $[r,1]^2$ of
$$
 x=r+p y^{d-1},\qquad y=r+p x^d.
$$
Suppose either $d r^{d-2}\le 1/8$ or $p$ is at least the corresponding threshold in the table. Then
$$
 1-M_p(\rho_*)=\frac{D y^d+d x^D}{d+D}.
$$
The budget curve has a strict corner at $\rho_*$. Among connected simple bases of edge density at most $1+\rho_*$, precisely the $(d,D)$-biregular bipartite graphs achieve this optimum for survival on the universal covering tree. No finite rooted network is optimal. In particular the theorem applies to **every $d\ge5$ and $p\ge1/2$**. Indeed $d/2^{d-2}\le1/8$ for $d\ge8$. At every fixed $p>0$ the analytic criterion holds eventually, and $p\ge\ln(8d)/(d-2)$ suffices.

| $d$ | Sufficient $p$ | End of finite check | Slabs |
|---:|---:|---:|---:|
| 3 | .732 | .959 | 9 |
| 4 | .581 | .824 | 9 |
| 5 | .486 | .708 | 13 |
| 6 | .422 | .621 | 11 |
| 7 | .380 | .553 | 11 |
| 8 | .346 | .500 | 12 |
| 9 | .319 | .458 | 14 |
| 10 | .297 | .422 | 14 |
| 11 | .278 | .392 | 16 |
| 12 | .261 | .367 | 16 |

All endpoints are exact rationals. The thresholds are sufficient only.

## Tree comparisons

Initialize every directed failure message at $r$, keep root messages fixed, and at each other departure vertex update a message to $r+p\prod_i u_i$ over incoming messages except the reverse incidence. This iteration increases to its least fixed point. At each nonroot its incoming product lower bounds actual failure. Indeed, traverse a simple route by deleting the departure vertex before testing continuation. Each failed first step, meaning a closed edge or failed continuation, is decreasing in independent edge states. The intersection probability is at least the product by positive association, which follows by conditioning on one edge and inducting on the remaining edges. The first edge is independent of its continuation test. Iterate and allow all nonbacktracking extensions with automatic success at the depth boundary. This can only decrease the product bound on failure. Take depths exceeding $m$, then the limit. On a rootless covering tree the recursion is exact for failure of survival by independence between branches.

For completeness the survival average on any finite connected simple base of density at most $1+\rho$ gives a lower bound on $M_p(\rho)$ for $\rho>0$. A base with positive survival has a cycle. Take connected covers of girth greater than $2T+2$. To build one, give each nonbacktracking closed walk of length $l\le2T+2$ a permutation coordinate. Prescribe opposite orientations as inverses and prescribe that the walk steps send successive letters $0,1,\ldots,l$ to the next letter, ending at $l$. Conflicts in a partial bijection would require an immediate reversal. Complete the permutations, use right multiplication by these tuples on the product group, and take a connected component. No listed walk closes since its product moves zero, and all fibers have equal sizes. In the cover of order $n>2T$, install a root edge independently at each site with probability $T^{-1/2}$. An open internal route to distance $T$ in its tree neighborhood provides at least $T+1$ distinct opportunities, giving miss probability at most $(1-p/\sqrt T)^{T+1}$. With probability tending to one there are at most $2n/\sqrt T$ installations by the variance bound. Averaging gives a deterministic choice with at least the survival average minus $o(1)$ mean success. Ensure at least one installation and add $\lceil h/\rho\rceil$ pendant root leaves for $h$ installations, restoring the budget at cost $o(n)$ sites. Finally $M_p$ is concave by identifying the roots of copies of two networks, approximating arbitrary weights from the feasible side by the relative nonroot counts.

## A local inequality

Here are sufficient conditions for the theorem. Assume $r<y<x<D/(D+2)$ and define
$$
 a=(d-1)p y^{d-2}<1,\qquad A=\frac{y^d}{r(1-a)}<r^{d-2},\qquad
 B_0=x^d+d p A x^{d-1},\qquad B_1=\frac{y^d}{x}.
$$
Choose $B_0<B<B_1$. In particular $A>B>0$. Use a nonincreasing price $\phi$ on $[r,1]$ with slopes $-A,-B,0$ on the successive intervals cut out by $y,x$, continuous and zero at $x$. Write
$$
 g=\phi(y)=B(x-y),\quad C=\phi(r)=A(y-r)+g,\quad
 L=y^d+dg,\quad U=x^D-Dg,\quad b=L-U,\quad \ell(k)=L+(d-k)b .
$$
Impose three further strict inequalities
$$
 \begin{aligned}
 r^{d-1}+(d-1)C&>L+b,\\
 p r^{d-2}&>b+C,\\
 b&>(1-x)\big[x^D+(D+1)A(y-r)\big]+g .
 \end{aligned}\tag{1}
$$

At a nonroot of degree $k$ with incoming messages $u_i$ write
$$
 J=\prod_i u_i +\sum_i\phi(u_i)
   -\sum_i\phi\left(r+p\prod_{j\ne i}u_j\right).
$$
We claim $J\ge\ell(k)$, with equality only at degree $d$ with all inputs $y$ or degree $D$ with all inputs $x$. First clip inputs to $[r,x]$. This preserves incoming prices and can only decrease $J$, strictly if any clipping occurs.

**Degree $d$.** At input $y$ throughout the outgoing messages are $x$. Clipping inputs above $y$ for the sole purpose of bounding outgoing deficits, telescoping the products and using the Lipschitz constant $A$ gives
$$
 \sum_i\phi\left(r+p\prod_{j\ne i}u_j\right)\le Aa\sum_i(y-u_i)_+ .
$$
The residual incoming price below $y$ is $A(1-a)=y^d/r$. On the other hand
$$
 \prod_i u_i\ge y^d\left(1+\sum_i\ln(u_i/y)\right),\qquad
 \ln(u_i/y)\ge\frac{u_i-y}{u_i}.
$$
For a low input use $(u_i-y)/u_i\ge(u_i-y)/r$ and for a high input use $(u_i-y)/u_i\ge(u_i-y)/x$. These pay the required changes in prices since $B<y^d/x$. Thus $J\ge y^d+dg$. The logarithmic bound is strict whenever some $u_i\ne y$.

**Degrees $k\ge D$.** All outgoing messages lie in $[r,y]$. Therefore
$$
 J=\prod_i u_i+pA\sum_i\prod_{j\ne i}u_j+\sum_i\phi(u_i)-kC .
$$
In each variable the first two terms have slope at most $x^{k-1}+(k-1)pA x^{k-2}$. This is at most $B_0$ because $x<D/(D+2)<d/(d+1)$. Hence $J$ is strictly decreasing in each input up to $x$, with minimum
$$
 f_k=x^k+k pA x^{k-1}-kC .
$$
Here $f_D=U$. The sequence is convex from $D$ on because the second forward difference of $k x^{k-1}$ is $x^{k-1}(1-x)[k(1-x)-2x]>0$. The last test in (1) says $b>f_D-f_{D+1}$ and therefore $f_k>\ell(k)$ if $k>D$. Also $f_D-f_{D+1}>C$ since $D(1-x)>x$.

**Degrees $k<d$.** Every outgoing message is at least $r+p r^{d-2}>x$ by $r^{d-2}>A>y^{d-1}$. The product slope in each variable is at least $r^{d-2}>A$, so $J$ has minimum $r^k+kC$. The first test in (1) proves strictness at $d-1$. The second proves strictness at every smaller degree by successive differences.

**Summation.** Internal prices cancel. At the root the extra incoming prices charged to nonroots total at most $C D_0$ for root degree $D_0$. Since $\sum_{v\ne o} k_v=2e-D_0$ we obtain
$$
 m(1-s(G))\ge m\ell(2e/m)+(b-C)D_0 .
$$
The coefficient $b-C$ is positive. This gives a strict finite-network bound and $1-M_p(\rho)\ge\ell(2+2\rho)$ for every budget. At $\rho_*$ the terms in $g$ cancel and the covering tree of $K_{d,D}$ gives equality. Equality on a connected rootless base forces each edge to join degrees $d,D$ by the two distinct input and output targets. Conversely every such base attains equality. Strict inequalities permit an interval of $B$ values. The corresponding supporting slopes $2b$ increase strictly with $B$, proving a corner by concavity.

## Normalized tests

Set $t=p r^{d-2}$, $X=x/r$, $Y=y/r$, $u=Y-1$, $v=X-Y$. Then
$$
 X=1+tY^{d-1},\qquad Y=1+r t X^d,\qquad
 \alpha=\frac{A}{r^{d-1}}=\frac{Y^d}{1-(d-1)tY^{d-2}},
$$
$$
 \beta_0=r(X^d+d t\alpha X^{d-1}),\qquad
 \beta_1=Y^d/X,\qquad \beta=B/r^{d-1}\in(\beta_0,\beta_1).
$$
Here $\beta_i=B_i/r^{d-1}$. Whenever $x,y<1$ the equations force $x>y$ since $x\le y$ would give $y^{d-1}>x^d$. The remaining conditions are
$$
 x<D/(D+2),\quad (d-1)tY^{d-2}<1,\quad r\alpha<1,\quad \beta_0<\beta_1
$$
and, by dividing the margins in (1) by $r^{d-1}$, $r^{d-2}$ and $r^d$ respectively,
$$
 \begin{aligned}
 P&=1+(d-1)r\alpha u+r^2X^D-2rY^d-2D r\beta v>0,\\
 Q&=p+r^3X^D-r^2(Y^d+2D\beta v+\alpha u)>0,\\
 R&=Y^d+2d\beta v-r(2-x)X^D-(1-x)(D+1)\alpha u>0 .
 \end{aligned}\tag{2}
$$

## Analytic tail for all probabilities

Assume $d r^{d-2}\le1/8$ and put $s=dt\le p/8$. Then $dp>2$. Otherwise $r^{d-2}\ge(1-2/d)^{d-2}\ge e^{-2}>1/8$, by $\ln(1-z)\ge-z/(1-z)$.

Since $(1+2t)^d\le e^{1/4}<4/3$, the pair $(1+2t,1+2t)$ is an upper solution to the normalized recursion. Iterating from $(1,1)$ gives
$$
 X^d,Y^d\le4/3,\quad X-1\le4t/3,\quad
 u\le4rt/3,\quad v\le p(X-1)\le4pt/3 .
$$
Indeed $r(1+2t)<1$ and $X>Y$ imply $u=r t X^d\ge r(X-1)$. We have $1-x\ge p(1-4/(3d\cdot8))>2/(d+3)$ by $dp>2$, giving the required bound on $x$. Also $a\le4s/3\le1/6$, $\alpha\le8/5$. Since $Y^d-1\le d u Y^{d-1}\le16s/9$,
$$
 \alpha-1\le(16/9+4/3)(6/5)s<4s,\qquad r\alpha<1 .
$$
Further, $X^D-1\le D(X-1)X^d\le64s/27$, so
$$
 \frac{\beta_0}{\beta_1}
 = r\frac{X^D}{Y^d}+\frac{du}{1-a}
 \le r+(64/27+8/5)s<r+4s<1.
$$
Use any $\beta$ in the full open interval. In particular $\beta\le4/3$.

To estimate (2) we keep the first-order cancellation in $P$. Since $\alpha\ge Y^{d-1}$, $Y^d-1\le d u Y^{d-1}$, $X^D-1\ge D(X-1)$ and $uY^{d-1}=r(X-1)X^d$, we get
$$
 \begin{aligned}
 P&\ge p^2-D r^2(X-1)(X^d-1)-2D r\beta v\\
 &\ge p^2-\tfrac{256}{81}s^2-\tfrac{128}{27}ps>0 .
 \end{aligned}
$$
For $Q$ use $Y^d-rX^D\le pY^d$, $t=s/d<ps/2$ and $1-r^2\ge p$. Thus
$$
 Q\ge p^2-p(Y^d-1)-2D\beta v-\alpha u
 \ge p^2-\left(\tfrac{16}{9}+\tfrac{128}{27}+\tfrac{16}{15}\right)ps>0 .
$$
For $R$ use $r(2-x)\le1-p^2$ and
$X^D-Y^d\le(X-1)X^d+d v X^{d-1}\le8ps/3$. Hence
$$
 R\ge p^2-(X^D-Y^d)-p(D+1)\alpha u
 \ge p^2-\left(\tfrac83+\tfrac{32}{9}\right)ps>0 .
$$
In these comparisons $D/d\le4/3$, $(D+1)/d\le5/3$ and $s\le p/8$. This proves the analytic part.

At fixed $p$ this full price interval gives the lower bound
$$
 M'_{p,-}(\rho_*)-M'_{p,+}(\rho_*)\ge
 2(2d+1)(x-y)r^{d-1}(\beta_1-\beta_0)
 \sim 2(2d+1)p^3r^{2d-2}.
$$
Indeed $x-y\sim p^2 r^{d-1}$, $\beta_0\to r$ and $\beta_1\to1$ by the same estimates. The expression after $\sim$ gives the asymptotic of this lower bound. The matching chord upper estimate is separate.

## Rational finite checks

Run `python pair.py` with assertions enabled. Only the standard library is used. For each tabulated $d$ the script takes the closed interval from the sufficient endpoint to the first grid point in thousandths where $8d r^{d-2}\le1$. On every slab both $r$ and $t$ decrease with $p$ since $p>1/(d-1)$. Iteration from $(1,1)$ shows that $X,Y$ are nonincreasing too. To bound these at a rational endpoint use the upper solution $Z=1+3t$, verifying $Z^{d-1}\le3$ and $rZ<1$. Starting below at $1$ and above at $Z$ rounded up, iterate the two recurrences 32 times, rounding each result out to the grid of multiples of $2^{-96}$. These are true enclosures at every step. No convergence tolerance is needed.

For the slab use lower endpoint bounds from the larger $p$ for $r,t,X,Y$, and upper bounds from the smaller $p$. Use monotonicity in each positive factor to enclose $\alpha,\beta_0$, and divide the bounds on $Y^d$ by the opposite bounds on $X$ for $\beta_1$. Require $\sup\beta_0<\inf\beta_1$ using the enclosures. For each parameter certify all prices
$$
 (3\beta_0+\beta_1)/4\le\beta\le(\beta_0+\beta_1)/2.
$$
Use $v\in[\max(0,X_{\rm lo}-Y_{\rm hi}),X_{\rm hi}-Y_{\rm lo}]$. In each term of (2) take lower factors for gains and upper factors for losses. All computations after the message bounds are exact fractions. Bisect failed slabs, abort at depth 30 and verify the total accepted width. The ten intervals require 125 accepted slabs in total, with maximum depth 10.
