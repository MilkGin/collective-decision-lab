# Corners in the budget curve and the exact cost of a bounded root degree

We work with a finite connected undirected network having one distinguished root, $m\ge1$ nonroots, no loops and $e\le(1+\rho)m$ edges. Only root edges may have multiplicity. Each edge independently opens with probability $0<p<1$. Write $s$ for the mean probability of connection to the root over nonroots, $M_p(\rho)$ for its supremum over all such networks. All limits in this note hold for fixed parameters. We give two structural results and replace the numerical step in Corollary 4 of [PR 1](https://github.com/raederhans/collective-decision-lab/blob/cc8b435fcb388467958d8561fac3e2c64759df75/study/diffusion13/extrema/structure.tex) by a counting argument.

## 1. The comparison used by the edge bounds

At each nonroot, the probability of failure is at least the product of the incoming limiting failure messages of [regular.md](regular.md). Here is the argument in detail.

First consider success by a simple path of length at most $T$. After a first step, delete the departure vertex and test for a continuation with one less unit of length. For each first edge the failure event means that this edge is closed or there is no such continuation. These events are decreasing in the independent edge states. Their intersection has probability at least their product by positive association. For completeness, condition on one edge and apply induction on the number of random edges to two decreasing indicators. Their conditional means are ordered in the same direction, so their covariance is nonnegative. Iterate with the indicator of the intersection for any number of events. Since the outgoing edge is independent of the test after deletion, this gives recursively a product lower bound on failure on the tree of simple paths. Reinstating forbidden steps except immediate reversals and allowing success at any depth-$T$ boundary can only increase the comparison success. Stop immediately at the root. Distinct terminal edges, including parallel ones, have separate slots. Boundary success initializes incoming messages at $1-p$. They increase monotonically with depth and are bounded by one. For $T>m$ every possible simple route is included. Taking the limit proves the assertion. This last limit need not be exact on a finite graph.

Conversely, for any finite connected simple base of positive covering-tree survival and density at most $1+\rho$, $\rho>0$, its average survival is achievable as a limit from below in the supremum sense. Recall the construction from PR 1. Lift to girth greater than $2T+2$. Such a cover can be made by assigning inverse permutations to opposite orientations of each edge. For each short nonbacktracking closed walk of length $l$ use a separate permutation coordinate mapping successive letters $0,1,\ldots,l$ along the walk. The prescriptions extend to permutations because an inconsistency would be an immediate reversal. Use the regular action of the product group on itself, so every prescribed walk has nonidentity product and cannot close. A connected component covers the base uniformly. With $n$ sites in the cover, install a root edge independently at each site with probability $T^{-1/2}$. On reaching depth $T$ internally, the chance to miss all open installations is at most $(1-p/\sqrt T)^{T+1}$. There are at most $2n/\sqrt T$ installations with probability tending to one by the variance bound, as $n>2T$ for a cyclic base. Averaging gives a deterministic choice up to $o(1)$. Add one connector if necessary and $\lceil h/\rho\rceil$ root leaves for $h$ connectors. This costs $o(n)$ sites and restores the budget. In particular, this proves the lower bounds on $M$ used in the crossing and regularity notes without the reverse variational formula.

## 2. A corner at each strictly certified regular optimum

**Theorem.** Fix $d\ge3$ and $1/(d-1)<p<1$. Suppose the continuous edge sum $J$ (denoted by $E$ with cap $Q=\beta$ in [regular.md](regular.md)) has unique maximum $\beta=2(c-z^d)/d>0$ at the pair of incoming messages $(z,z)$, where $z<1$ solves $z=1-p+pz^{d-1}$, $z^d<c<1$. Put $\rho_d=d/2-1$ and $S=1-z^d$. There exists $\eta=\eta(p,d)>0$ such that for **every** $\rho\ge0$,

$$
M_p(\rho)\le S+\beta(\rho-\rho_d)-\eta|\rho-\rho_d|,
\qquad M_p(\rho_d)=S .
$$

Consequently the concave function $\rho\mapsto M_p(\rho)$ is not differentiable at $\rho_d$. Its left derivative exceeds its right derivative by at least $2\eta$. The attachment probability $p$ stays fixed. In particular the certified cases include at least four distinct corners at $p=1/2$, namely $\rho=3/2,2,5/2,3$.

**Proof.** The cover of $K_{d+1}$ gives the lower bound at $\rho_d$. Let $t=1+\rho$, $u=mt-e\ge0$, $k_v$ denote full degrees and $D_0$ the root degree. Summing the charge identity at each nonroot and using the preceding comparison gives
$$
m[S+\beta(\rho-\rho_d)-s]\ \ge\ \beta u+\sum_{a\in E}(\beta-J_a).
$$

Choose a small interval $(z-\epsilon,z+\epsilon)\subset(1-p,1)$. An edge is good if both incoming messages are in this interval, and bad otherwise. Let $b$ be the number of bad edges. By compactness each bad edge costs at least $\gamma>0$ on the right, including every root edge. At an endpoint with one good edge the failure product is $x(y-1+p)/p$ in terms of that edge's incoming and outgoing messages $x,y$. Choose $\epsilon$ so it lies strictly between $(z+\epsilon)^{d+1}$ and $(z-\epsilon)^{d-1}$ whenever the edge is good. This is possible by continuity at $z^d$. Therefore a nonroot with all edges good has degree $d$. Moreover **no** vertex can have $d+1$ good incidences, even if other incidences are bad, since its product would then be too small. If a nonroot has degree different from $d$, at least one incidence is bad and its degree is at most $d+1$ times the number of bad incidences. Thus
$$
D_0+\sum_{v\ne0,\ k_v\ne d}k_v\le2(d+1)b .
$$

All degrees are positive, so $|k_v-d|\le d k_v$. Summing degrees now gives
$$
2m|\rho-\rho_d|\le 2u+D_0+\sum_{v\ne0}|k_v-d|
\le2u+2d(d+1)b.
$$
Take $\eta=\min\{\beta,\gamma/[d(d+1)]\}$ and the supremum over networks. To check concavity, combine copies of any two admissible graphs at a common root. Both cost per nonroot and mean success combine with weights proportional to the nonroot counts. Arbitrary weights are limits of such weights by choosing the copy counts, approaching the desired cost from below. Taking success arbitrarily close to each supremum proves concavity. The derivative conclusion follows by dividing the two one-sided inequalities by the respective increments. This argument does not locate any exact transition in $p$.

The degree bound gives a quantitative form of rigidity at the corner. In particular, at fixed $\rho_d$ the total degree in irregular vertices plus the root is $O(m(S-s))$. The additional short-cycle argument and a counterexample to sufficiency are in [stability.md](stability.md).

## 3. A fixed number of root edges has an exact price

**Theorem.** Fix $\rho>0$ and a positive integer $D$. For each order $m$ let $A_m(D)$ maximize $s$ under the additional condition $D_0\le D$. Then
$$
\lim_{m\to\infty} A_m(D)=[1-(1-p)^D]\,M_p(\rho).
$$
The same limit holds if parallel edges are disallowed. In particular any cap $D_m\to\infty$, however slowly, recovers the unrestricted limit. This statement concerns the root alone, not a maximum-degree constraint on the entire graph.

**Upper bound.** Percolate just the internal graph. Components with fewer than $T=\lceil m^{3/4}\rceil$ vertices can contribute at most $DT/m$ in total fraction reached. Every larger component is hit with conditional probability at most $1-(1-p)^D$. Let $X$ be their total fraction. To see that $\mathbb E X\le M_p(\rho)+o(1)$ uniformly, discard the old root and install $k=\lceil\sqrt m\rceil$ independent uniform root incidences with replacement. Connect every untouched underlying internal component by one additional root edge. At most $D$ such components exist, by connectivity before percolation. Add $\lceil(k+D)/\rho\rceil$ leaves for budget balance. Conditional on the internal open graph, the new miss probability for any large component is at most $\exp(-pkT/m)$. Averaging, the expected number reached among original sites is at least $m(1-e^{-pkT/m})\mathbb E X$. For every deterministic installation it is at most $(m+\lceil(k+D)/\rho\rceil)M_p(\rho)$. This proves the bound, using the unrestricted optimum only as a comparison.

**Lower bound.** Fix a finite near-optimal network $G$ on $a$ nonroots. Take $G$ simple by Theorem 1 of PR 1, even for the unrestricted version, since its root will become an internal vertex. The paper also gives a direct construction using distinct ports that does not require this theorem. Identify the roots of many copies at an internal vertex $v$. Join the true root to $D$ distinct new vertices. Join each of them to $v$ by $j=\lfloor\sqrt m\rfloor$ private paths of length two. These connectors use $b=1+D+Dj$ nonroots including $v$ and $h=D+2Dj$ edges. Reserve $R=b+\lceil h/\rho\rceil$ sites, take $\lfloor(m-R)/a\rfloor$ copies and fill remaining sites by pendant leaves at $v$. The connector and padding edges cost at most the number of sites outside the copies plus $h$ extra. By the choice of $R$, the number of sites outside copies is at least $h/\rho$ and is $o(m)$ for fixed $G,D$. The probability to reach $v$ is
$$
1-\left[1-p\big(1-(1-p^2)^j\big)\right]^D\longrightarrow 1-(1-p)^D .
$$
It is independent of success inside each copy, which must pass through $v$. Take first $m$ large and then $G$ arbitrarily close to optimal. For $D_m\to\infty$ compare with any fixed $D$ and then let $D$ increase.

PR 1's giant-component problem has no designated root. For example, in the regular regimes the familiar giant-size theorem for high-girth regular expanders can give bounded-degree witnesses for that unrooted problem. The obstruction just proved is specific to the rooted version.

## 4. Removing the computer certificate from finite nonattainment

**Proposition.** For $p=1/2$ and $\rho=1$, if the internal graph is a forest then
$$
s\le \frac{27}{32}-\frac{3}{32m}.
$$
This is sufficient to exclude all such finite optimizers without any coefficient table.

**Proof.** Write $n$ for the internal edge count. Count the expected number of failures contributed by open components consisting of one or two nonroots and no root. A singleton at $v$ costs $2^{-k_v}$. An internal pair $v,w$ requires their unique edge open and the other $k_v+k_w-2$ edges closed, then contributes two failures. These counts do not overlap at a site. Therefore
$$
m(1-s)\ge\sum_{v\ne0}2^{-k_v}
+\sum_{vw\ {\rm internal}}4\cdot2^{-k_v-k_w}.
$$

Put $b_k=\min(2,(k-3)_+)/64$. For positive integers $k,j$,
$$
2^{-k}\ge (4-k)/8+k b_k,\qquad
4\cdot2^{-k-j}\ge1/32-b_k-b_j .
$$
In the first inequality check $1,\ldots,5$ directly, after which the right hand side is negative. For the second, a positive right hand side requires either both degrees at most three or one four and the other at most three. These cases give the claim. Since internal degrees are at most full degrees, the correction totals cancel or leave a nonnegative remainder. Now $\sum_{v\ne0}k_v=e+n\le2m+n$ gives
$$
m(1-s)\ge m/4-3n/32.
$$
Use $n\le m-1$. On the other hand the $4$-regular covering tree gives $1-((\sqrt5-1)/2)^4>27/32$.

For completeness the other case is the strict lift argument of PR 1, Proposition 3. Choose a cycle, a shortest approach from the root meeting it at $v$, and another cycle vertex $u$. Failures through either of the two cycle edges from $u$, testing continuation after deleting $u$, both depend strictly on an edge of the approach. Open the remaining approach edges and cycle edges and close every other edge to see pivotality. Conditional on the shared edge the two failures are still positively associated, and their conditional means have strictly positive covariance. Intersecting all other failures preserves a strict gain over the product since each probability is positive. In the depth-$m$ comparison now require actual root contact, allowing no artificial success at the boundary. This gives a strictly better tree success at $u$ and a weak improvement everywhere else. Lift internal components to girth greater than $2m+2$ with equal fiber sizes by repetition and restore the original root incidences at each copy to a common root. All stopped depth-$m$ comparisons are realized in these tree neighborhoods, with independent terminal edges. The density is unchanged. Thus a finite graph with an internal cycle is improvable too. Finitely many possible graphs at bounded $m$ then force $m\to\infty$ in any optimizing sequence.
