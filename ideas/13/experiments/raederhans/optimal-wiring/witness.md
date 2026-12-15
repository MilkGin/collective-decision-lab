# A finite obstruction from an irregular core with 24 regular branches

Let $M_p(1)$ denote the supremum of mean connection probability to a root in a connected network with $m$ nonroots, at most $2m$ edges and independent edge opening probability $p$. Write $S_R=1-z^4$ for survival on the four-regular tree, with

$$
z=(\sqrt{4/p-3}-1)/2,\qquad z=1-p+pz^3
$$

in the supercritical range considered here.

**Proposition.** There is one connected simple base of mean degree four whose universal-cover survival exceeds $S_R$ throughout

$$
0.506759330133\le p\le0.506762964 .
$$

The high-girth lift and sparse root installation argument therefore gives $S_R<M_p(1)$ on the same interval. Combined with the earlier layered construction through the left endpoint, this excludes four-regular optimality for **every** $0<p\le0.506762964$. This does not identify the first point of optimality.

## The base

Start with 26 vertices labeled A through Z. Add 12 vertices of class $D$ and seven of class $E$. Their neighbor lists among the 26 vertices, one word per new vertex, are

| Class | Neighbor lists |
|---|---|
| $D$ | DTV AXY CRP ESK AFW EFM ICZ IDQ HBL HJU GJN BGO |
| $E$ | GXUMLZ JVZOWN BKLQWN HUQOPM FDVSPR ACRSYT EIKTYX |

The letters D and E in the words denote original vertices. Every original vertex has degree three. At each class $D$ vertex install two additional edges to fresh vertices at level one. Each new vertex through level $H-1$ gets three new children at the next level, with $H=10$. For each class $D$ vertex separately, form a cycle on its $2\cdot 3^{H-1}$ descendant leaves and add the matching joining opposite leaves. This gives all leaves three distinct neighbors in their level. All new vertices have degree four.

The connected 45-vertex core has final degree sum $26\cdot3+12\cdot5+7\cdot6=180$, including its 24 incidences to the branches. The final order is $45+24(3^{10}-1)/2=708621$.

## Search criterion

The search varied bipartite core incidences by edge exchanges, including trials with several ratios of class sizes. A useful way to evaluate proposals cheaply is to let every added branch continue as an infinite regular tree. An incoming message from a branch is then $z$. If $t$ goes from its parent into the branch, the difference from $z$ at the next step away from the core is multiplied by $q=pz^2$. The aggregate gain in survival in this branch, summed without normalizing by order, is

$$
z^3(z-t)\sum_{i\ge0}(3q)^i=\frac{z^3(z-t)}{1-3q}.
$$

This explains why irregular cores can be screened without constructing their branches. The proof below checks the selected finite base including all leaf closures. It needs neither optimality of the search nor an infinite-branch approximation.

## Finite certificate

For each directed base edge the failure message on the covering tree is the least fixed point of the updates

$$
u_{i\to j}=1-p+p\prod_{h\sim i,\ h\ne j}u_{h\to i}.
$$

This follows by starting at $1-p$ and taking increasing limits of the finite-depth failures. The site failure is the product of all incoming messages. A vector in $[1-p,1]$ whose update is no larger than itself is therefore a simultaneous upper bound.

**Core.** Partition the parameter interval adaptively into cells $[a,b]$. At $a$, substitute an upper bound on $z(a)$ on all edges entering the core from the added branches. Find and verify an upper vector on the directed core edges. Write $U$ for an upper bound on the sum of the resulting 45 site failures. At each class $D$ vertex let $t$ bound the message sent into either of its branches, omitting that branch's reverse incidence in the update.

The verifier checks $t<z(b)$ at each such vertex. For any $p\in[a,b]$, take the same core upper vector, the bounds $t$ on the 24 outward edges, and $z(p)$ on every remaining directed edge, including all inward edges. This is a simultaneous upper bound. On the core the update decreases with $p$ for fixed inputs, and $z(p)\le z(a)$. At any branch site all inputs are at most $z(p)$, so its update is at most $1-p+pz(p)^3=z(p)$. In particular the gain over the regular tree, summed over the core, is at least $45z(b)^4-U$.

**Branches.** For a branch message $u\le z$ use the relative deficit $1-u/z$. If three inputs have deficits $h_1,h_2,h_3$, the output deficit at a degree-four vertex is

$$
q\left[1-\prod_{j=1}^3(1-h_j)\right],\qquad
q=pz^2=\frac{z^2}{1+z+z^2}.
$$

Both $q$ and $z$ decrease with $p$. The above map increases with all deficits and with $q$. At level $i$ let $x_i$ bound the deficit from the parent below, and $y_i$ bound each of the three other incoming deficits below. Initialize $x_1=1-t/z(b)$ and every other entry at zero. Keep $x_1$ fixed, use $q=q(b)$ and simultaneously update

$$
\begin{aligned}
x'_{i+1}&=q[1-(1-x_i)(1-y_i)^2] &&(1\le i\le H),\\
y'_i&=q[1-(1-y_{i+1})^3] &&(1\le i<H),\\
y'_H&=x'_{H+1}.
\end{aligned}
$$

The last identity uses the other two incoming leaf edges and the parent when sending along a leaf edge. The paired branches share the same bounds. Each iterate bounds the actual fixed-point deficits below by induction. Every number of iterations is valid, and 68 suffice here. The two branches together contribute at least

$$
2z(b)^4\sum_{i=1}^H 3^{i-1}\left[1-(1-x_i)(1-y_i)^3\right]
$$

to total survival gain. The checker adds these terms over the 12 pairs and includes the core gain. Strict positivity proves the result after dividing by the order.

**Arithmetic.** Run `python -B witness.py` with assertions enabled. The verifier uses integers, exact rational interval endpoints, and scale $10^{22}$. Integer square root encloses $z$ between consecutive scale units. For the core, rounded iterates only propose a vector. Exact integer cross-multiplications verify all inequalities, and the products and outgoing bounds are rounded up. For branch deficits, products expressed as $1-\prod(1-h)$ are evaluated exactly on the represented grid before rounding the resulting lower bound down. Cells are retained only for positive lower bounds, and bisection preserves both endpoints.

The run accepts 132 cells. In units of $10^{-22}$ the smallest certified lower bound for the **sum** of survival gains is 1040607619159, and the separate right-endpoint check gives 16901242241648. The smallest certified mean gain therefore exceeds $1.4\cdot10^{-16}$. These small signs are determined by directed integer bounds.
