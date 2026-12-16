# Removing the degree bound from the four-type theorem

Use the notation, percolation parameter $p=1/2$ and mean internal degree budget four of [types.md](types.md). In particular, the number of types is the size of an equitable vertex partition, taken separately in each connected component. Internal graphs are finite and simple. Parallel edges are allowed only at the root. A type can have arbitrarily large degree.

**Theorem.** With at most four types per component and no maximum degree restriction, the sharp mean universal-cover survival probability is $S_{36}$, attained by the alternating degree-three, degree-six tree. Along optimizing sequences, all but a vanishing fraction of vertices belong to alternating components. The same sharp bound and necessary condition hold for limiting mean success in rooted graphs with $m$ nonroots, at most $2m$ edges and $o(m)$ root edges, with the type restriction on the internal graph.

Consequently **five** is the least number of equitable types per component sufficient to exceed $S_{36}$ in either formulation. The 44-vertex witness in [crossing.py](crossing.py) gives the strict lower comparison. The five-type optimum without a degree bound remains open here.

## A uniform bound on cores

Write $b=0.855$ and $\sigma=1675595/10^7$. Give a vertex with success $s$ and degree $d$ the adjusted value $s-\sigma(d-4)$. For now assume minimum degree two. We claim every connected component with at most four types has mean adjusted value at most $b$ unless it is alternating. This is already proved through maximum degree eight by [types.cpp](types.cpp).

For maximum degree between nine and seventeen, the **mid** calculation below proves the claim directly. When at least one type has degree at least eighteen call all such types high. Each high vertex has adjusted value minus $b$ bounded above by

$$
1-b+4\sigma-\sigma d\ \le\ -a d,\qquad
a=\sigma-\frac{1-b+4\sigma}{18}=\frac{1222685}{10^7}.
$$

Allow every high vertex to succeed unconditionally. On the low side of each low-high edge retain an independent edge to this certain success, called a stub. Its failure factor is $1/2$. Charge $a$ to its low endpoint, using the high endpoint's deficit. Ignore any remaining deficit on high-high edges. This relaxation can only increase the bound on total adjusted value.

The remaining low vertices have at most three types in each component, with $h_i$ stubs per vertex of type $i$. Each connected low component must have at least one stub by original connectivity. Its internal neighbor table $N$ is still equitable, and

$$
2\le d_i=h_i+\sum_j n_{ij}\le17.
$$

The **stub** calculation proves the mean of $s_i-\sigma(d_i-4)-a h_i$ is below $b$ for every such table, using the relaxed success probabilities. This also covers single low vertices. If no low vertices remain, the high-vertex inequality alone suffices.

## Finite verification

Run both this supplement and the verification in [types.md](types.md).

~~~sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic unbounded.cpp -o unbounded
./unbounded
~~~

Order types by nondecreasing total degree $d_i$. For mid tables take $k=1,\dots,4$, $h_i=0$ and $d_k\ge9$. For stub tables take $k=1,\dots,3$ and $\sum h_i\ge1$. Both calculations impose $2\le d_i\le17$.

Enumerate each labeled spanning tree on the type indices. On every tree pair independently assign both positive directed counts subject to the row capacity seventeen. Recover positive integer weights $w_i$ as in [types.md](types.md), extending along the tree from type zero. For each remaining pair $i,j$, balance forces its counts to have the form

$$
(n_{ij},n_{ji})=q(w_j/g,w_i/g),\qquad
g=\gcd(w_i,w_j),\quad q\in\{0,1,\ldots\}.
$$

Enumerate all these multiples respecting the row capacities. Every connected, balanced table is covered, possibly more than once. Once the off-diagonal sums are fixed, choose sorted degrees and allowed stub counts. These determine the diagonal entries.

The optimistic upper bound for adjusted value minus $b$ in a row, ignoring the stub charge, is

$$
G(d)=1-b-2^{-d}-\sigma(d-4).
$$

This uses the event that every incident edge closes. Since $G(d+1)-G(d)=2^{-d-1}-\sigma<0$ for $d\ge2$, every unfinished row may use its smallest possible degree, accounting for the running order, assigned off-diagonal counts, and the final-row condition. The code prunes a partial table only if the weighted sum of these upper bounds, less charges already assigned, is strictly negative. Increasing the current degree or stub count cannot restore feasibility.

For each remaining table use the same rounded-down iteration as [types.md](types.md) with $P=2^{23}$. The stub factor $2^{-h_i}$ enters each site product and is never removed when updating a low-low edge. Starting all low-low messages at one half, the first update is still exactly $P/2+P/2^{d_i}$. With $T_i$ the integer lower bound on the scaled site failure, the strict test is

$$
10^7\sum_i w_i T_i >
P\sum_i w_i\left(1450000-1675595(d_i-4)-1222685 h_i\right).
$$

All computations use integers. Individual weights are bounded by $17^3=4913$, and scaled arithmetic in the pruning and comparison steps is bounded in magnitude by $P\cdot4\cdot4913\cdot 50000000<2^{63}-1$. Indeed even the sum of absolute contributions per row is bounded by $1450000+13\cdot1675595+17\cdot1222685+10^7/4<50000000$ in pruning. The later failure comparison evaluates the two sides separately. Message products never exceed $P^2$. Even with repeated trees there are at most $16\binom{21}{4}^4$ completed tables per run before pruning.

| Calculation | Types | Tree assignments before pruning | Trials after pruning | Last update needed |
|---|---:|---:|---:|---:|
| stub | 1 | 1 | 2 | 1 |
| stub | 2 | 289 | 462 | 4 |
| stub | 3 | 117,912 | 264,658 | 7 |
| mid | 1 | 1 | 0 | 0 |
| mid | 2 | 289 | 144 | 4 |
| mid | 3 | 117,912 | 48,959 | 5 |
| mid | 4 | 77,507,488 | 26,087,831 | 6 |

The tree column counts choices of the labeled tree and both directed counts per tree pair. The trial column counts completed tables sent to the message iteration, including repeated tables. The program exits with an error if any trial remains undecided after 64 updates or either count disagrees.

## Leaves, mixtures and rigidity

Peel vertices of degree at most one in simultaneous rounds until the 2-core remains. Whole types disappear in each round because all remaining degrees are type-dependent. A connected component with nonempty core consists of that connected core and pendant trees. On the universal cover, these finite branches do not affect survival at a core site. Each peeled vertex must cross its parent edge to survive, so has success at most one half. Each peeled vertex removes exactly one edge in the aggregate. The adjusted contribution per peeled vertex, accounting for both ends of the removed edges, is therefore at most

$$
c=1/2+2\sigma=0.835119<b.
$$

A pure tree has zero survival and mean adjusted value at most $4\sigma<b$.

An alternating core has mean degree four, and hence adjusted mean $S_{36}>b$. If it has any attachments, an entire surviving type must have an attachment at each of its vertices. This type has proportion at least $1/(4\cdot6^3)$ in the core. Indeed the surviving type graph is connected with at most four types, and the ratio of class sizes across an adjacent pair is at most six. Thus the peeled fraction in that component is bounded below by $1/(1+4\cdot6^3)$. This supplies a uniform positive gap below $S_{36}$ for every nonalternating component, including those whose core is alternating. Averaging over components and using the degree budget proves the upper bound and rigidity. The alternating example attains the bound.

## Rooted sequences with sparse root incidences

Work with the internal graph and give each vertex the same degree adjustment using internal degrees only. Its total adjustment is nonnegative. The following bounds permit an additive $o(m)$ error in the total adjusted score.

For vertices outside all cores, charge each reached vertex to an open edge along a shortest route toward the root. These edges are distinct, and are either removed internal edges or root edges. If $t$ vertices are outside the cores and $u$ components are pure trees, there are $t-u$ removed internal edges. Their contribution including both ends in the degree adjustment, plus the contribution of the $o(m)$ root edges to expected successes, is at most

$$
\tfrac12(t-u)+4\sigma t-2\sigma(t-u)+o(m)
=ct+(2\sigma-1/2)u+o(m)\le ct+o(m).
$$

Mark every core site incident to the root, and also each core site whose attached trees contain a root incidence. There are $o(m)$ marks. Treat high core sites as certain successes, as in the stub bound, using degrees **in the core**. The low core graph now has maximum degree seventeen. At any fixed radius $r$, only $o(m)$ low sites are within low-graph distance $r$ of a low mark. Elsewhere success requires either crossing an open stub or reaching depth $r$ in the low graph. This also covers components having no high sites, with zero stubs.

The tree version of this event is an upper bound. Explore the low open cluster in breadth-first order and embed new discoveries into the slots of the corresponding typed tree. An edge to an already discovered endpoint need not be tested. All unused slots can receive independent fresh states. Tests of edges to high sites still require an open edge, and can be stopped on the first success. The coupling preserves the product law since every actual new test is independent of the past. The finite-depth bounds decrease to the relaxed cover values as $r$ grows, uniformly over the finitely many low tables. First taking the sequence limit at fixed $r$, then sending $r$ to infinity, proves the same mean bound and necessity statement. Sharpness follows from the alternating-base construction in [types.md](types.md). This argument uses sparsity of root incidences and leaves the positive-density root regime open.
