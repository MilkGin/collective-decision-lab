# How far can a local report be reused?

Research notes for [Q13](../../../README.md) · [Article plan](PLAN.md) · [Checks and limitations](REPORT.md)

## 1. Contract

A connected simple graph on $N$ vertices is public. Exactly $s$ vertices in a set $S$ start active at time zero. An edge stays live throughout a run with common independent probability $0<p<1$. Each hop costs one round. Write $M_t=NF_t$ for the expected **count** reached by $t$, including seeds. The common report is the histogram of isomorphism classes of induced, rooted, seed-marked balls of radius $r$, with vertex identities removed. The sender knows $S$. Only the additional deterministic fixed-length message is charged. The decoder knows the graph and report and later learns $t\in\{1,\ldots,H\}$ and price $c\in[0,N]$. Approving earns $M_t-c$ and rejecting earns zero. Ties allow either action.

Write $\rho=N\varepsilon$ for the regret budget in units of one reached vertex. By default $p$ is known. A separate variant reveals it only to the decoder after the message. Worst-case lengths maximize over feasible public reports, and where stated over graphs of order $N$. There is no distribution on layouts, prices or deadlines.

For a class with possible counts $[l,u]$ at a query time, approving loses at most $(c-l)_+$ and rejecting loses at most $(u-c)_+$. The worst of the better choice over prices is $(u-l)/2$, attained at the midpoint. Hence a common message works iff the diameter is at most $2\rho$ at every requested time, and for every admissible $p$ if revealed late. This is the project's [diameter criterion](../../../../../study/diffusion13/paper/main.tex). The public report gives all $M_t$ through $r$ by averaging rooted activation probabilities. In particular when $H=r+1$ only one coordinate remains.

## 2. The last missing distance classes

**Theorem 1.** Fix $H\ge2$, take $r=H-1$ and three seeds. On every tree the two counts

$$
 U=\#\{\{i,j\}\subset S:d(i,j)=2H-1\},\qquad
 W=\#\{\{i,j\}\subset S:d(i,j)=2H\}
$$

suffice for zero regret. Use **all** pairs, including paths passing through the third seed. The same three bits work for every common $p$, even chosen after transmission. For every fixed $H$ and all sufficiently large $N$ the worst-case minimum is three bits. For $H=2$, $N\ge15$ suffices. The same upper bound holds on graphs of girth greater than $6H$.

### What the receiver already knows

For a target $v$, take the nonempty subsets $J$ of seeds within distance $H$. In a tree the probability that every seed in $J$ reaches $v$ is $p^{e(v,J)}$, where $e$ counts distinct edges in the union of their unique routes to $v$. Sum these terms with signs $(-1)^{|J|+1}$ by inclusion–exclusion, then sum over $v$. A length-zero route is allowed. Terms involving a route through another seed cancel in this expansion without any special path filter.

Let $A_H$ be the signed sum over terms whose route union has diameter at most $2H-2$. The report determines $A_H$. In each ball enumerate targets and subsets with routes contained in that ball. Count a term only if its union has the specified diameter bound and the root is a center of that union. Weight it by one for a unique center and by one half at each of two centers. Every such union fits around each of its centers in radius $H-1$. All decisions in this counting rule are invariant to local renaming. The same argument applied to paths between marked endpoints supplies the multiset of all seed-pair distances at most $2H-2$.

For $H=2$ there is a direct implementation. Let $a_v$ count adjacent seeds and $d_v$ be the degree. Then

$$
 A_2=3+\sum_{v\notin S}[1-(1-p)^{a_v}]\,[1+(d_v-a_v)p].
$$

Indeed a diameter-two term has a unique central vertex. Sum the expected coverage in each closed star using only its own marked vertices. The terms of diameter zero overcount seed $v$ by $d_v$ and the net terms of diameter one overcount each seed–nonseed edge by $p$. Subtracting both gives this formula. The numbers of seed pairs at distances 1 and 2 are $\sum_{v\in S}a_v/2$ and $\sum_v\binom{a_v}{2}$, respectively.

### What is missing

A longer union must have two seed endpoints at distance $2H-1$ or $2H$, since every target-to-seed distance is at most $H\le2H-2$. The target must be one of the two middle vertices of the first path or the sole middle vertex of the second. Moving off the path would add at least two to the sum of the two distances. Thus the pair terms subtract $2p^{2H-1}U+p^{2H}W$.

A triple correction occurs precisely when all three pair distances are at most $2H$ and their maximum $D$ exceeds $2H-2$. In that case the one or two centers of the minimal subtree joining the three seeds are exactly the common targets within $H$ of all three. The subtree has $e=(d_{12}+d_{13}+d_{23})/2$ edges, since each edge is traversed by two pair paths. It follows that

$$
 M_H=A_H-2p^{2H-1}U-p^{2H}W+
 \begin{cases}
 (2H+1-D)p^e &\text{if the triple correction occurs},\\
 0 &\text{otherwise}.
 \end{cases}
$$

The decoder can tell whether all three distances are accounted for, and needs only their multiset. When the girth exceeds $6H$, the radius-$H$ target balls are trees, every path of length at most $2H$ is unique between its endpoints, and the three short pair paths cannot form a cycle. This gives the same argument. In a forest of such paths, any triangle of pair distances has even perimeter. Consequently $U+W\le3$ and $U$ must be even when $U+W=3$. The table below lists the eight possible messages. Neither seed identities nor $p$ enter their encoding.

### A matching family

Put $x=(A_H-M_H)/p^{2H-1}$. In the table all three distances exceed $2H-2$. The second column gives lengths from a common median **before** adding $H-2$ to each arm. The final column is a separate small witness for $H=2$.

| Word | Base lengths | $(U,W)$ | $x$ | Seeds on the 15-vertex tree |
|---|---|---|---|---|
| 000 | 3,3,3 | 0,0 | $0$ | 4,10,14 |
| 001 | 2,2,4 | 0,1 | $p$ | 4,9,14 |
| 010 | 1,3,3 | 0,2 | $2p$ | 2,6,9 |
| 011 | 2,2,2 | 0,3 | $3p-p^{H+1}$ | 2,9,14 |
| 100 | 1,2,4 | 1,0 | $2$ | 4,9,12 |
| 101 | 1,2,3 | 1,1 | $2+p$ | 2,9,12 |
| 110 | 0,3,3 | 2,0 | $4$ | 1,9,12 |
| 111 | 1,2,2 | 2,1 | $4+p-p^H$ | 1,9,14 |

Use the depth-$3H$ ball of the infinite 3-regular tree. Place each seed at its shifted length down a distinct branch from the center, using the center itself for length zero. Every seed is at depth at most $H+2$. Its entire radius-$(2H-2)$ neighborhood is regular up to that boundary. No radius-$(H-1)$ ball sees two seeds. Thus replacing the unmarked balls affected by each seed with their marked versions yields the same report for all eight rows. A path appended at an outer leaf does not change these local replacements. The five values $0,p,2,2+p,4$ already force at least five messages, hence three bits. At $H=2$ all eight are distinct, since $2-3p+p^3=(1-p)^2(2+p)>0$. At longer horizons the table need not be ordered or collision-free.

**Small witness.** Take the path 6–5–4–3–2–1–0–8–9–10–11–12 and add 3–7 and 0–13–14. Every triple in the final column has seed degrees $(1,2,2)$ and five distinct adjacent nonseeds of degrees $(2,2,2,2,3)$. The public reports coincide. Vertex 7 is at distance at least two from every listed seed set, so a path attached there preserves the report equality and the two-round counts. This construction gives a sufficient size, without claiming minimality.

## 3. The value of each bit

**Theorem 2.** Under Theorem 1 with fixed $p$, put

$$
 d=\frac{2\rho}{p^{2H-1}},\qquad
 a=3p-p^{H+1},\qquad b=4+p-p^H,\qquad
 m=\max\{2,\min(a,b-a)\}.
$$

The worst-case optimal bit lengths at sufficiently large $N$ are $3,2,1,0$ on $[0,p),[p,m),[m,b),[b,\infty)$ respectively in **normalized width** $d$. The upper bounds hold at every size. At $H=2$, $m=2$ and the thresholds in count units are $p^4/2,p^3,p^3(4+p-p^2)/2$.

**Proof.** In a fixed report class a message is an interval of width $d$ in $x$. For the displayed table, consecutive rows can be paired at width $p$, and the five separated points above force at least five intervals below that width. A single interval needs width $b$. Two intervals of width $w$ must cover both extremes. They may be placed at $[0,w]$ and $[b-w,b]$, so the least possible $w$ is the maximum of $\min(x,b-x)$ over the table. The entry $2$ forces at least 2, only $a$ can force more, giving $m$.

For completeness, condition on the number of **short** pairs, those at distance at most $2H-2$. With exactly one, of length $\ell$, possible deficits are contained in $\{0,p,2\}$ plus

- $2p-p^{1+\ell/2}$ and $4-2p^{\ell/2}$ if $\ell$ is even,
- $2+p-p^{(1+\ell)/2}$ if $\ell$ is odd.

This follows by the parity and triple correction above. Combining $0,p$ saves one interval at width $p$. At width 2, one interval covers $[0,2]$ and one covers the sole possible value above it. With two short pairs, at most one far pair can contribute. A triple correction can only reduce its deficit into $[0,2]$, and there are at most three candidates. With three short pairs the deficit vanishes. This proves all upper bounds.

**Price and reliability both revealed later.** If the same message must work for every $0<p<1$, the thresholds in **count units** become exactly $1/2,1,2$, for any $H\ge2$. The lower bounds follow by taking $p$ arbitrarily close to one. For two bits pair adjacent table rows independently of $p$. For one bit group the first five rows together and the remaining three together. The first group's unnormalized width is at most 2 since $3p^{2H}-p^{3H}\le2$. The second has width at most $p^{2H-1}(2-p^H)\le2$. For no message the width is at most $p^{2H-1}b\le4$ by monotonicity in $p$. With one short pair use the preceding groupings, separating the possible high candidate by its distance pattern. With at least two short pairs the same bounds are immediate. The decoder uses the midpoint at the revealed $p$.

**A stronger baseline at two rounds.** Even adding the full histogram of nearest-seed distances leaves a worst case of exactly two extra bits at zero regret on trees for $N\ge15$. That histogram gives $M_2$ at $p=1$, so only ties at $p=1$ within a public class can survive. The eight rows give $0,1,2,2,2,3,4,4$ at $p=1$. The one-short-pair lists above have multiplicity at most two for any value, and the other classes contain at most three candidates. Rows 010, 011, 100 of the small witness have the same nearest-distance counts $(3,5,4,2,1)$, and at every interior $p$ their deficits $2p,3p-p^3,2$ are strictly increasing. Vertex 7 is two hops from a seed in each, so extension preserves this histogram equality. The nearest-distance report is a stronger comparator when given **in addition** to the local report. It alone does not imply that report.

## 4. One more deadline changes the order

**Theorem 3.** Fix $s\ge2$, $r\ge1$, $H\ge r+1$, a common $p\in(0,1)$ and a nonnegative constant count loss $\rho$. Let the maximum degree grow without a fixed cap. For trees the worst additional cost stays bounded as $N$ grows at $H=r+1$ and is $\Theta(\log N)$ for $H\ge r+2$. The same statements hold when $p$ is disclosed after the message. At $H\le r$ the cost is zero.

**Bounded part.** For any fixed number of seeds apply the centered inclusion–exclusion argument in Section 2. Each unreported term requires a pair at distance $2H-1$ or $2H$. Such a pair has at most two possible central targets, and at most $2^{s-2}$ choices of other seeds in the term. There are at most $2\binom{s}{2}2^{s-2}$ missing terms. Send the sign and the union edge count (at most $sH$) for each in a padded list. This costs a constant depending on $s,H$ and works simultaneously for every $p$. This proof also applies at girth greater than $4H$, where target balls are trees and all paths of length at most $2H$ are unique between their endpoints.

**Lower bound on trees.** First take two seeds. Put $L=\lfloor 2\rho/p^{2r+3}\rfloor+1$. Use $m$ arms from a fixed seed $z$. Arm $i$ goes $r+1$ edges to hub $b_i$ and another $r+1$ edges to candidate $v_i$. Give $b_i$ exactly $iL$ pendant leaves. At every $v_i$ build $m-1$ additional private arms. For each $j\ne i$ go $r+1$ edges to a private hub with $jL$ leaves and another $r+1$ edges to a blank endpoint. All interiors are disjoint except where specified.

Compare layouts $\{z,v_i\}$. All unmarked radius-$2r$ balls around the candidates agree, since each sees one branch of each type and cannot see the far endpoint. The two seeds are $2r+2$ apart. Thus no radius-$r$ ball sees both, and marking a candidate changes the public histogram in exactly the same way for each $i$. The individual expected counts through $r+2$ also agree, since every candidate has one branch of each type through that depth.

At time $r+2$ the common targets are precisely $b_i$, its two neighbors on the connecting path and its $iL$ pendant leaves. The first three have intersection probability $p^{2r+2}$ each, the others $p^{2r+3}$ each. Consequently

$$
 M_{r+2}=C-3p^{2r+2}-iL p^{2r+3}
$$

with $C$ independent of $i$. Consecutive values differ by more than $2\rho$. The tree uses $O_{r,p,\rho}(m^3)$ vertices. Take $m$ proportional to $N^{1/3}$ with a small constant. Extend a dummy endpoint by a long path to pad the size and place any $s-2$ extra fixed seeds well beyond all variable neighborhoods and at distance greater than $2(r+2)$ from the variable seeds. This leaves the differences intact. The $m$ possibilities require $\Omega(\log N)$ bits. Sending the fixed number of seed identities gives an $O(\log N)$ upper bound. A protocol handling later $p$ must in particular handle $p=1/2$.

**Scope.** The logarithmic statement uses a fixed number of vertices' worth of loss. It does not assert growth at fixed positive fractional tolerance. With a fixed degree cap, fixed $H$ and fixed $s$, all reached vertices lie in a bounded union of balls. Sending the isomorphism type of this marked union costs $O(1)$ bits. In the lower-bound family, an observer who already knows the candidate list can infer the chosen candidate from any valid message. This is an example of possible identification, not a general privacy guarantee.

## 5. Why network structure matters

**Sharp boundary for bounded communication.** Keep $H=r+1$, fixed $s\ge2$, and the other fixed parameters of Theorem 3. On graphs of girth greater than $4H$ the same constant upper bound applies. Allow cycles of length $4H$ and the worst cost becomes $\Theta(\log N)$, even if all shorter cycles are forbidden. This is a statement about the graph class, not every graph containing such a cycle.

Take $L=\lfloor 2\rho/p^{2H}\rfloor+1$ and an integer $m$. Build modules indexed by $j=L,2L,\ldots,(m-1)L$. Each has two ports of degree $mL$, joined by $j$ internally disjoint paths of length $2H$. At each port add $mL-j$ private pendant paths of length $2H$. Connect modules in a chain by bridges between the ends of spare pendant paths. Choose the two ports of one module as the seeds. All ports have the same radius-$(2H-2)$ view, and their radius-$(H-1)$ affected regions are disjoint. Every layout therefore gives the same public report. Only the path midpoints are reached from both sides by time $H$. They have two disjoint routes. For two seeds,

$$
 M_H=2+2mL\sum_{a=1}^H p^a-jp^{2H}.
$$

Again the spacing exceeds $2\rho$. The graph has $O_{H,p,\rho}(m^2)$ vertices, has no cycle shorter than $4H$, and can be padded as before. For $m\ge3$ there is a $4H$ cycle. The matching upper bound sends seed identities. In the intermediate girth range $4H<g\le6H$ the bounded-cost result holds, but the proof of exactly three bits in Section 2 need not apply.

**What if the seed count grows?** For $H=2,r=1$ and maximum degree at most a fixed $\Delta\ge2$, the exact worst-case cost is $\Theta_\Delta(\log s)$ for $s\to\infty$, $N\ge5s$. For an upper bound send a histogram of marked rooted two-balls containing at least one seed. There are fixed finitely many types and at most $(1+\Delta^2)s$ such roots. For a lower bound on a path, put the first seed two edges from the left end and use gaps of length 4 or 5 between successive seeds. There is room for at least two unused sites after the final seed. The one-hop report is fixed. If $j$ gaps have length four, then $M_2=s(1+2p+2p^2)-jp^4$. The $s$ possible values force $\lceil\log_2 s\rceil$ bits. This comparison uses all seed counts and cannot be inferred solely from the three-seed formula.

## 6. Explicit failures on the 15-vertex tree

At $p=0.9$, the sets $\{4,9,12\}$ and $\{1,6,9\}$ have the same one-hop report and $(U,W)=(1,0)$ at $H=2$. Both give $M_2=10.902$. They give $M_3=12.557559$ and $13.438920$ respectively, reversing the decision at price 13. These are the same two records evaluated later, without updating the observation radius.

At the same $p$, $\{2,6,7,9\}$ and $\{2,7,9,14\}$ have the same one-hop report, nearest-distance histogram and distance-three and distance-four pair counts. With four seeds the two-round counts are $11.343190$ and $11.284141$. The pair-count statistic is no longer sufficient. This does not prove that every three-bit encoder fails for four seeds.

[Finite checks](check.py) include all edge states of the eight small layouts, the two failures, the shifted-arm constructions, interval covers and both growing families. [Replay](replay.py) checks the $H=2$ formula against the repository's recurrence. These are diagnostics for the proofs, not a claim of independent human verification.
