# Stability under a strict regular edge bound

This statement is conditional only on the specified inequalities. It applies pointwise at each parameter for which the regular edge certificate proves a unique maximum.

**Proposition.** Fix $d\ge3$ and $1/(d-1)<p<1$. Put $\rho=d/2-1$ and let $z<1$ be the positive solution of $z=1-p+pz^{d-1}$ below one. Write $S=1-z^d$. Suppose the continuous edge-charge sum has a unique maximum at equal incoming messages $x=y=z$, of value $q=2(c-z^d)/d>0$ for some $z^d<c<1$. Take the root message to be $1-p$, and the charge at the root to be zero, as in the regular certificate. Then

1. No finite rooted graph under this budget achieves $S$.
2. In every rooted sequence with success tending to $S$, the root degree tends to infinity and is $o(m)$, where $m$ counts nonroots. The slack in the edge budget is $o(m)$.
3. For each fixed radius the internal neighborhood of a uniformly sampled nonroot, with probability tending to one, is a ball in the $d$-regular tree and has no root incidence. In particular, any finite connected simple rootless base under the corresponding density budget whose covering tree achieves $S$ must itself be $d$-regular.

Here uniqueness concerns the entire closed message square. Continuity at a site failure of zero follows because $-\log x$ stays bounded for $x\ge1-p>0$, and at failure one the positive part vanishes in a neighborhood since $c<1$.

## Proof

Write $J_e$ for the sum of charges at the ends of an edge and $s$ for mean success. The certificate gives

$$
m(S-s)\ \ge\ q(dm/2-|E|)+\sum_{e\in E}(q-J_e).
$$

All terms on the right are nonnegative. Every connected rooted graph with a nonroot has at least one root edge, and each root edge has a message $1-p<z$. Compactness and strictness bound its slack away from zero. This proves the first assertion and forces $m\to\infty$ in an optimizing sequence. For every fixed $\eta>0$, only $o(m)$ edges can have either message outside $(z-\eta,z+\eta)$, again by compactness. Call these edges exceptional. Choose $\eta$ small enough that all root edges are exceptional.

Except for $o(m)$ vertices, every incident edge at a nonroot is nonexceptional. At such a vertex, any incident message pair $x,y$ with $x$ incoming determines the failure product $f=x(y-1+p)/p$. This is arbitrarily close to $z^d$ for small enough $\eta$. Choose $\eta$ so that $f$ lies strictly between $(z+\eta)^{d+1}$ and $(z-\eta)^{d-1}$ for every nonexceptional pair. A degree at most $d-1$ or at least $d+1$ is then impossible. Thus all but $o(m)$ nonroots have degree exactly $d$. Since the total degree is at most $dm$, the exceptional vertices and root together touch only $o(m)$ edges. For every fixed $T$, growing out from them by at most $T$ steps through degree-$d$ vertices excludes only $o(m)$ more sites.

For a remaining site $v$, explore the open component by breadth-first search, stopped at distance $T$. Each fresh edge to an undiscovered endpoint is tested independently, and edges to discovered vertices need no test. Couple this search into bond percolation on the $d$-regular tree by using the same tests in the corresponding incident slots of the tree. Each discovered site after the first uses one slot for its discovery edge. Give independent fresh states to all unused slots in the tree. The adaptive procedure preserves the product law because each new test is independent of the past. Success at $v$ requires reaching depth $T$ since there is no nearby root incidence. Hence its probability is at most $S_T$, the probability of reaching that depth in the regular tree, with $S_T\downarrow S$.

Suppose a fixed positive fraction of sites lie on internal simple cycles of length at most $j$. Take any fixed $T>j$. Excluding the $o(m)$ sites above, prescribe a cycle traversal from each such $v$ of length $l\le j$. In the tree, open just the next traversal edge at each of the first $l$ vertices, closing all its forward siblings. This event has probability

$$
p^l(1-p)^{d-1+(l-1)(d-2)}.
$$

It is defined also on unused slots. In particular, the slot returning to the start uses an independent tree draw even if the corresponding undirected edge was already found closed at the first step. At the step returning to $v$ the actual search discards that slot, so it dies without reaching depth $T$. From the repeated vertex in the tree require infinite forward survival, independently of the prescribed edges. This has probability $1-z^{d-1}>0$. Thus each such site loses at least a constant $\delta_j>0$ against $S_T$, independent of $T$. Choosing $T$ large and then taking the sequence limit contradicts optimality. Consequently only $o(m)$ sites lie on cycles of each bounded length. A non-tree ball of radius $r$ contains a cycle of length at most $2r+1$ by a breadth-first spanning tree. Growing fixed neighborhoods, as before, now proves the local limit claim.

Finally the exploration to depth $T$ uses only internal edges. For success at least one of the $r_0$ independent root edges must be open. Thus

$$
s\le S_T\big(1-(1-p)^{r_0}\big)+o(1)
$$

for every fixed $T$. A bounded subsequence of $r_0$ is impossible since $S>0$. The bound $r_0=o(m)$ and the vanishing normalized budget slack already follow from the initial inequality. For a finite rootless base with optimal covering probability, apply the high-girth lift and sparse installation construction from PR 1. The lifted degree frequencies agree with the base up to a vanishing fraction of additional sites and incidences, so the base is $d$-regular.

## Limitation

Even the degree and local-neighborhood conditions together do not suffice for optimality. Start with $j$ disjoint copies of a growing high-girth connected $d$-regular graph, attaching each copy by a single edge to the common root. Add $\lceil j/\rho\rceil$ pendant sites at the root to meet the budget. Let $j$ and the copy order grow. The root degree diverges, its proportion tends to zero, budget slack stays bounded, and the local limit is the $d$-regular tree. Yet almost every site must both reach internal depth $T$ and use the one open connector of its own copy. Hence $\limsup s\le p S<S$.
