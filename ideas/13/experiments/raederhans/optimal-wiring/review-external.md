# Independent review of the corner argument and disclosure consequences

## A finite one-sided certificate for adjacent degrees

The following argument proves the adjacent-degree theorem of `profile.tex` for **every $p\ge1/2$ and integer $d\ge6$**, subject as usual to $p<1$. It also gives the asymptotically sharp jump at every fixed $0<p<1$ as $d\to\infty$ by taking the full admissible slope interval.

Use $r=1-p$, $D=d+1$ and the least solution $x=r+p y^{d-1}$, $y=r+p x^d$. Put $G_d=y^d$, $G_D=x^D$. Define
$$
\begin{aligned}
\Delta&=x-y,\\
L&=\max\{(d-1)p y^{d-2},\ d p x^{d-1}\},\\
W&=\max\{y^{d-1},x^d\},\\
A&=r^{d-1}\Delta,\\
B&=\left(x^d+\frac{WL}{1-L}\right)\Delta,\\
C&=\frac{W(x-r)}{1-L}.
\end{aligned}
$$
Suppose $\Delta>0$, $L<1$, $y^{d-1}\le r^{d-2}$ and $B<c<A$. Define the affine line $\ell_c$ by
$$
\ell_c(d)=G_d+dc,\qquad \ell_c(D)=G_D-Dc .
$$
The last two tests are
$$
r^{d-1}>\ell_c(d-1),\qquad
r^{d+2}>\ell_c(d+2)+(d+2)C.\tag{1}
$$
Then $1-M_p(\rho)\ge \ell_c(2+2\rho)$ for all $\rho\ge0$. Equality holds at $\rho_*=dD/(d+D)-1$ by the covering tree of $K_{d,D}$. Only biregular bipartite connected simple bases attain this covering optimum, and no finite rooted graph attains it. The open strict tests give a nontrivial interval of supporting slopes and therefore a corner.

### Proof of the finite criterion

Use the actual limiting failure messages $u$ of the manuscript. Call degrees $d,D$ good and all other nonroots low or high according as their degree is below $d$ or above $D$. Count the root as high for purpose of classifying the source of a message. At a good vertex the target pairs (outgoing, incoming) are $(X_d,Y_d)=(x,y)$ and $(X_D,Y_D)=(y,x)$. Any low source sends at least $r+p r^{d-2}\ge x$.

Let $n_d,n_D$ count directed incidences joining equal good degrees, separated by that degree. Let $n_0$ count directed incidences from high into good. Define
$$
R=\sum_{v\ \mathrm{good}}\sum_{v\to a}(X_{k_v}-u_{v\to a})_+,
\qquad
S=\sum_{v\ \mathrm{good}}\sum_{a\to v}(Y_{k_v}-u_{a\to v})_+ .
$$
Clipping all inputs at the incoming target before telescoping yields
$$
R\le LS,\qquad
S\le R+\Delta n_D+(x-r)n_0.
$$
Indeed an input appears in $k-1$ outgoing products with coefficient at most $pY_k^{k-2}$ after clipping. Mixed good edges match targets. An equal-degree edge at $d$ already has source target $x>y$, so only an equal-degree edge at $D$ incurs the extra $\Delta$. Hence
$$
R\le \frac{L}{1-L}[\Delta n_D+(x-r)n_0].\tag{2}
$$

At a good site of degree $k$ and incoming target $Y$, bound the product change from $Y^k$ below by summing
$$
g_k(u)= r^{k-1}(u-Y)_+-Y^{k-1}(Y-u)_+
$$
over incoming slots. First lower all inputs below $Y$ and then raise the other inputs. The first multipliers are at most $Y^{k-1}$ and the second at least $r^{k-1}$. The function $g_k$ is increasing with Lipschitz constant at most $W$. Replace every good source by its target at a total cost at most $WR$. Now subtract $c$ at each incoming degree-$d$ slot and add $c$ at each incoming degree-$D$ slot, thereby comparing the products with $\ell_c$.

* Mixed good edges cancel. Same-degree contributions per directed incidence are $A-c$ at $d$ and $c-x^d\Delta$ at $D$.
* Low sources contribute at least $A-c$ at $d$ and at least $c$ at $D$.
* High sources cost at most $W(x-r)$ per slot. At $d$ use $y^{d-1}(y-r)+c\le W(x-r)$ because $c<A\le W\Delta$. At $D$ this follows from $x^d(x-r)-c\le W(x-r)$.

Combining with (2) gives
$$
\sum_{v\ \mathrm{good}}(f_v-\ell_c(k_v))
\ge (A-c)n_d+(c-B)n_D-Cn_0.\tag{3}
$$
At other nonroots use the failure lower bound $r^k$. The sequence $r^k-\ell_c(k)$ is strictly convex and negative at $d$, so (1) implies positivity for all $k\le d-1$. Likewise $r^k-\ell_c(k)-kC$ is strictly convex and negative at $D$ since $C>A>c$, and positive at $D+1$. It is therefore positive for all $k>D$. Writing $-b_c$ for the slope of $\ell_c$, the same last increment implies $b_c>C+p r^D>C$. Thus $n_0\le D_0+\sum_{v\ \mathrm{high},\ v\ne o}k_v$ is fully paid for, including at the root by the extra $b_c D_0$ in the sum of the lines. Summing (3) proves the criterion using the comparison lemma of the manuscript. Every exceptional vertex, root incidence or same-degree edge gives a strict surplus. The proof applies without a root term to covering trees.

### Uniform hand estimates for $p\ge1/2$, $d\ge6$

Write
$$
P=p r^{d-2},\quad X=x/r,\quad Y=y/r,\quad
\alpha=Y^{d-1},\quad \beta=r X^d.
$$
Then $X=1+P\alpha$, $Y=1+P\beta$, and $P\le 2^{1-d}$ by monotonicity in $r\le1/2$. The bounds
$$
1\le\alpha\le1.11,\qquad r\le\beta\le.62
$$
hold by induction from $X=Y=1$. Indeed $\alpha'\le\exp(.62\cdot5/32)<1.11$ and $\beta'\le\exp(1.11\cdot6/32)/2<.62$. Both strict estimates follow from $e^t\le1+t+t^2/[2(1-t/3)]$ for $0\le t<3$. Thus $\Delta>0$, $r\alpha<1$ and
$$
L\le\max\{(d-1)P\alpha,\ dP\beta\}<.175.
$$
We have $W=r^{d-1}\alpha$, $A/r^d=P(\alpha-\beta)$, $C/r^d=P\alpha^2/(1-L)$ and $B/A\le.62+1.11\cdot.175/.825<.86$. Use any $c=\gamma A$ with $.95\le\gamma<1$.

Let $T_j(t)=1+t+\cdots+t^{j-1}$. Then $Y^d-1=P\beta T_d(Y)$ and $X^D-1=P\alpha T_D(X)$. Convexity in the exponent gives $T_d(Y)\le d(1+\alpha)/2\le1.055d$ and $T_D(X)\le D(1+X^d)/2\le1.12D$, using $X^d\le\exp(1.11\cdot6/32)<1.24$. Both sums are at least their numbers of terms.

The first margin in (1), divided by $Pr^d$, equals
$$
\frac{p}{r^{d-1}}-2\beta T_d(Y)+r\alpha T_D(X)-(3d+1)\gamma(\alpha-\beta)
\ge \frac{1-r}{r^{d-1}}+r(1.89d+2)-1.11(3d+1)>0.
$$
Indeed the right-hand function decreases in $r\le1/2$ since $2^{d-1}>1.89d+2$, and at $r=1/2$ it is positive starting at $d=6$ and increases thereafter.

The second margin in (1), divided by $Pr^d$, equals
$$
\frac{p}{r^{d-2}}+\beta T_d(Y)-2r\alpha T_D(X)+(3d+2)\gamma(\alpha-\beta)-(d+2)\frac{\alpha^2}{1-L}.
$$
This is at least
$$
2^{d-3}+d\cdot.62-1.12(d+1)\alpha+.95(3d+2)(\alpha-.62)-(d+2)\frac{\alpha^2}{.825}.
$$
Here the coefficient of $\beta$ after replacing the sums and $\gamma$ is negative. The expression is concave in $\alpha$. At $1$ and $1.11$, direct rational substitution bounds it below by $2^{d-3}-.73d-3.30>0$ for $d\ge6$. This proves (1) for the entire indicated range. The jump in budget derivative is at least $.1(2d+1)A$ by the interval of slopes $2(G_d-G_D+(2d+1)c)$.

### Fixed-$p$ asymptotics

For fixed $p$ and large $d$, the manuscript's supersolution $r+2p r^{d-1}$ gives $X,Y=1+O_p(r^d)$, $L=O_p(d r^d)$, $W=O_p(r^d)$ and $C=O_p(r^{2d})$. We have $A=p^2 r^{2d-2}(1+O_p(d r^d))$ and $B=rA+O_p(d r^{3d})$. The two margins in (1), divided by $r^d$, tend uniformly for $B<c<A$ to $p^2/r$ and $p^2$ respectively, while $r\alpha\to r<1$. Thus the entire interval applies eventually. Its slope length is $2(2d+1)p^3 r^{2d-2}+O_p(d^2r^{3d})$. The adjacent chords of the three covering witnesses in `profile.tex` give the matching upper bound as there.

## A direct bridge to disclosure budgets

This section independently derives the fixed-density communication formula from the graph optimization and the diameter criterion. It does not require a window theorem or any statement about information as an input to the graph optimization. The fixed-density formula and the delay construction come from `frontier-density.tex (PR 1)`. The adaptive exploration proof, inverse threshold jumps and explicit interpretation at the new corners are given here to isolate the dependencies.

Retain $r=1-p$ and use $h$ for the public neighborhood radius. On a public connected simple graph of order $N$ and cycle rank at most $\lfloor\rho N\rfloor$, write $F_t$ for the expected fraction at open distance at most $t$ from the private seed set. The graph and histogram of marked radius-$h$ balls are public. Put $w=2\epsilon>0$ for regret tolerance $\epsilon$. A message class is admissible precisely when at each deadline its range of $F_t$ is at most $w$. Necessity uses a cost midway between the two extreme values. Sufficiency thresholds at their midpoint at each deadline. Let $\mathsf B_N(\rho,w)$ be the worst-case fixed-length bit cost.

For every fixed $\rho>0$, $0<p<1$, fixed $h$ and $w>0$, set $J=\lceil M_p(\rho)/w\rceil-1$. Then
$$
\mathsf B_N(\rho,w)=J\log_2(N/\ln N)+O(1),
$$
and $J=0$ gives zero bits for every $N$.

### Direct upper code, including exact ties

A reached nonroot has one open edge toward the root on a shortest path. These edges are distinct, so $M_p(x)\le p(1+x)$, with $M_p(0)=p$ by the rooted star. Concavity by root identification and mixing implies $0\le M_p(y)-M_p(x)\le p(y-x)$ for $0\le x\le y$. Identify the $k\ge1$ seeds to one root, discard loops and attach $k$ fresh root leaves. Nonseed distances to the seed set are preserved and the new graph has $N$ nonroots and rank at most $\lfloor\rho N\rfloor+k-1$. Hence
$$
F_\infty-F_0\le M_p(\rho+(k-1)/N)-pk/N\le M_p(\rho)-p/N.\tag{4}
$$
The value $F_0$ is public. Empty seeds have constant curve. If $J=0$, the entire class already fits one message.

For the temporal bound, expose the open graph by breadth-first search from all seeds at once. Before processing layer $i$, let $b_i$ count the untested edges from this layer to undiscovered vertices. Test them all. Write $I_i$ for the indicator that the next layer is nonempty. Its conditional expectation is $1-r^{b_i}$. After termination set $b_i=I_i=0$. The product of $I_i/(1-r^{b_i})$ for the first $T$ layers, with $0/0=0$, has expectation at most one by conditioning. On survival to level $T$ one has $\sum b_i\le |E|$ since each edge is tested once. Concavity of $\ln(1-r^b)$ on $b>0$ yields
$$
\Pr(\text{level }T\text{ is nonempty})\le(1-r^{|E|/T})^T
\le\exp(-T r^{|E|/T}).
$$
Choosing $T=\lceil C N/\ln N\rceil$ with $C> (1+\rho)|\ln r|$ makes this $o(N^{-1})$, uniformly in the graph and seed set. This bounds $F_\infty-F_T$ as well.

Use width $w'=w-p/[2N(J+1)]$ for sufficiently large $N$. Encode the first time up to $T$ that $F_t-F_0$ reaches $j w'$ for each $1\le j\le J$, with a separate symbol for no such time. By (4) the total increase is strictly below $(J+1)w'$. Equal codes therefore have diameter at most $w'$ through $T$. Later they have diameter at most $w'+o(N^{-1})\le w$. The $(T+2)^J$ bound on code count proves the upper estimate even when $M_p(\rho)/w$ is integral.

### Matching lower packing

When $J\ge1$, continuity gives $0<\rho'<\rho$ and a fixed finite rooted graph with $m$ nonroots, rank at most $\rho'm$ and mean success $a>Jw$. Build $J$ groups. In each, take a chain of $u=\lfloor cN/\ln N\rfloor$ links starting at a hub. Each link consists of $\lceil 3\ln N/[-\ln(1-p^2)]\rceil$ independent two-edge paths with private intermediate vertices. Consecutive groups' initial hubs are joined by simple paths of length $4u+2m+10$. For each extra multiplicity index among the graph's root edges, make an auxiliary hub for that group and attach it to the initial hub by one more bundled link.

Use as many disjoint copies of the nonroots as fit, distributed equally among groups up to one copy. In a copy send each former root incidence to its assigned group hub, assigning distinct hubs to parallel incidences. This is simple. Each copy contributes exactly $m$ new vertices and its original cycle rank. Add fewer than $m$ unused vertices as pendant leaves. All noncopy vertices and their edges use $O_{p,J}(cN)+o(N)$ resources, with the fixed auxiliary hub count contributing only $o(N)$. For sufficiently small fixed $c>0$ this fits the public rank constraint.

Split chain indices in $[u/3,2u/3]$ into $J$ successive windows and restrict the entire list to a grid of step $m+3$. Place one seed at a chain junction in each group, using the corresponding window. The marked histograms agree because the radius-$2h$ neighborhoods of all allowed positions are identical and disjoint between groups. These neighborhoods describe precisely every altered radius-$h$ ball.

For different layouts choose their first differing group and the earlier position $i$ there. Its chain reaches the initial and auxiliary hubs by time $2i+2$ with probability $1-o(1)$ by a union bound on bundle failures. At time $2i+2+m$ its attached copies therefore contribute expected fraction at least $a/J-O(c)-o(1)$, using independence of the copy edges and simple paths of length at most $m$. The later position and all subsequent groups are too late to reach their copies, preceding groups agree on their copies, and the connecting paths cannot be crossed by then. Charging all noncopy vertices adversely still leaves a difference greater than $w$ for small enough $c$. Thus $\Omega((N/\ln N)^J)$ messages are necessary.

### Inverse thresholds and the sizes of their corners

Let $j\ge1$ be an integer and define the rank density needed for coefficient at least $j$ by
$$
R_j(w)=\inf\left\{\rho>0:\lim_{N\to\infty}
\frac{\mathsf B_N(\rho,w)}{\log_2(N/\ln N)}\ge j\right\}.
$$
The defining condition is exactly $M_p(\rho)>jw$. The function $M_p$ is strictly increasing. Indeed $M_p(\rho)\le1-r^{2+2\rho}<1$ by the isolated-site event and Jensen, whereas parallel stars of unbounded multiplicity show $M_p(\rho)\to1$. Concavity forces all finite right slopes to be positive. Thus for $p<jw<1$,
$$
R_j(w)=M_p^{-1}(jw)
$$
and the coefficient is still $j-1$ at that exact positive density. If $jw\le p$ the infimum is zero, and if $jw\ge1$ the defining set is empty.

For $w_*=M_p(\rho_*)/j$ at any positive corner,
$$
R'_{j,+}(w_*)-R'_{j,-}(w_*)=
j\left(\frac{1}{M'_{p,+}(\rho_*)}-\frac{1}{M'_{p,-}(\rho_*)}\right).
$$
For fixed $p,j$ the jump is asymptotic to $j/(2r^d)$ at regular corners, using the manuscript's two marginal estimates. At the adjacent-degree corners the slopes on both sides are asymptotic to $2pr^d$ by the supporting lines and adjacent chords. The same formula then gives jump asymptotic to $j(2d+1)p/(2r^2)$. The density derivative here is taken with respect to $w$, twice regret tolerance. Derivatives with respect to $\epsilon$ are twice as large. This inference fixes the tolerance and density before sending $N$ to infinity. It does not assert a moving-parameter law.

## Review of the prior draft and integer checks

I did not find a counterexample to the claims in the supplied `BudgetCorners.tex`, `profile.tex`, `regular.py` or `crossing.py`. The finite criterion above is an independent alternative to the two-sided error estimates of `profile.tex`. The newer two-price argument in `pair.md` reaches a wider finite range. The alternatives need not both appear in the paper.

* The small-degree charge criterion uses $q$ decreasing with $p$ by the reciprocal geometric sum. In particular the $1/2$ factor in the bound $q\le .52^{d-2}/2$ comes from evaluating at $p=1/2$. The five rational lower tests at $(z,q)=(.544,.081)$ give $H_j$ approximately $.02959413,.01377756,.00452199,.00129599,.00361114$.
* The approximate adjacent-degree support argument correctly counts both directions of each same-degree edge. Its remaining term involving exceptional slots must include the affine incidence charge as well as the exceptional message. Both have order $O_p(r^{2d})$ per slot. The exact version (3) above makes this explicit. Supporting slopes bound the derivative jump from below, with the chords providing the upper bound.
* The assertion on the fixed source-degree cap can make the leaf budget transparent. For $a$ auxiliary vertices and $h$ auxiliary edges, set aside $\lceil h/\rho\rceil$ sites in addition to the $a$ if convenient. If $b$ sites are in copies and $l$ are leftover leaves, then $m=a+b+l$ and the total edge count is at most $(1+\rho)b+h+l\le(1+\rho)m$ provided $l\ge h/\rho$. Every old root edge gets a distinct designated port, reused across copies with distinct endpoints. This makes the construction simple even for parallel incidences in the original graph.
* The local stability cycle event does need an independent draw in a previously unused tree slot. It is not an assumption of independence of the two orientations in the graph. On the event in the draft the search has already tested the reverse graph edge closed at the starting site, so the unused return slot in the tree is fresh. The text covers this.
* I reran the current scripts with assertions active. For the six interval runs `regular.check()` gives 95,307 direct, 91,392 gradient and 3,015 Hessian boxes. The two scaled antisymmetric eigenvalue enclosures are $[6231007562,6231007563]$ and $[-7968192965,-7968192964]$. I checked the centered mixed differentiation, the interval signs, the log-series and rounding bounds. For `crossing.check()` the early count is 38 and the $L_7$ bracket is $[506759330133,506759330134]\cdot10^{-12}$. The derivative bound is close to the claimed threshold, but $0.51\cdot3\cdot0.7^2=0.7497<3/4$ is valid. At $p=.505$ the scaled lower decimal integers for $T,R,H$ are $861913542416422,862318113852964,862412019366369$.
* One editorial risk affects the final scope paragraph in `BudgetCorners.tex`. “At this density” follows the discussion of degree three. The unrestricted open value there should be identified explicitly as $M_{1/2}(1)$ at mean degree four, if this is the intended target.

A separate optional simplification for the new two-price proof is that $J$ is concave in each coordinate separately on each price segment. Indeed its own incoming price is affine on the segment, the site product is affine in this coordinate and each negative outgoing price is concave as the negative of a convex function composed with an affine function. Consequently at bounded degree a minimum occurs at a vector of knots. Following clipping to $[r,x]$, only the counts of $r,y,x$ need checking. A strict unique minimum among these knot patterns also proves uniqueness throughout by successive linear interpolation from below.
