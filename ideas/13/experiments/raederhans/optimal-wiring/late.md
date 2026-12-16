# A relative exponential tail for late arrivals

The proof below first uses the original block constants as a direct answer to the audit. The final paragraph records the stronger bound from the separate [support estimate](strengthen.md).

This lemma strengthens the deadline truncation in Proposition 4 of the disclosure manuscript, revision cc8b435. It is a mathematical proof separate from the numeric certificates. Only one exploration is needed.

## Lemma

Consider a finite undirected multigraph with distinct source and target. Each link $l$ has integer length $j_l\ge1$ and independently opens with probability $q_l\le p^{j_l}$, for fixed $0<p<1$. Write $S$ for the open distance between the terminals, infinite if disconnected. For any positive integer $T$ suppose the number $m$ of links satisfies $m\le KT$. Put

$$
\alpha=-\ln p,\qquad B=4K/\alpha,\qquad
\delta=\exp[-B/(1-p)],\qquad \gamma=\frac{\alpha\delta}{4(1+B)}.
$$

Then

$$
\Pr(T\le S<\infty)\le\delta^{-1}\exp(-\gamma T/2)\Pr(S=\infty).
$$

Only $p$ and the bound $K$ enter these constants. Link lengths and vertex degrees may be arbitrarily large.

## Proof

**Exploration and filtration.** Activate the source at time zero. When the first endpoint of a previously unscheduled link is reached at time $i$, schedule its test at time $i+j_l$ if its other endpoint is still unreached. Reveal the state only at the scheduled time. At a tie reveal the entire batch, mark every new arrival, then schedule new tests. A test whose recipient has already been reached may still be revealed on schedule but has no effect. By induction on integer times this procedure gives the shortest open distances. Indeed, each reported arrival traces an open route of the reported length. The penultimate vertex on a shortest open path is reached at its own shortest distance and can deliver on its final link unless the destination was already reached.

Let $\mathcal F_i$ contain the revealed batches through time $i$, including all consequent arrival and scheduling decisions. Call a link pending at $i$ if exactly one endpoint is reached and its test time is strictly later than $i$. The list is $\mathcal F_i$-measurable. Conditional on each feasible history all unrevealed states retain their independent initial laws. This follows inductively because the identities of the next tests are chosen from the history, without using their outcomes. The same assertion holds at any bounded stopping time by partitioning on its possible values.

**Cost of a cut.** Write $C_i=\sum_{l\text{ pending at }i} p^{j_l/2}$. A link contributes for at most $j_l$ instants. Since $x\exp(-x)\le1$ for $x\ge0$, every realization satisfies

$$
\sum_{i\ge0} C_i\le \sum_l j_l p^{j_l/2}\le 2m/\alpha\le BT/2.
$$

Call $i$ cheap when $C_i\le B$. At least $T/2$ of $0,\ldots,T-1$ are cheap. At a cheap time the conditional probability of all pending links being closed is at least $\delta$, since $-\ln(1-q_l)\le q_l/(1-p)\le p^{j_l/2}/(1-p)$. Any already tested link from the reached set to its complement must be closed. Hence on simultaneous failure there is no subsequent arrival.

**Waiting for the next vertex.** At a cheap time $i$, let $X$ be the delay to the next new vertex, infinite if no new vertex is reached. When $X<\infty$ a currently pending open link must deliver at time $i+X$, and its length is at least $X$. Thus

$$
\begin{aligned}
\mathbb E[\exp(\gamma X)\mathbf1_{\{X<\infty\}}\mid\mathcal F_i]
&\le 1-\delta+\sum_{l\text{ pending at }i}q_l(\exp(\gamma j_l)-1)\\
&\le 1-\delta+\frac{4\gamma}{\alpha} C_i \le 1 .
\end{aligned}
$$

Here the random variable inside the expectation is defined to be zero at infinity. For the second inequality use $\gamma\le\alpha/4$ and
$q_l(\exp(\gamma j_l)-1)\le \gamma j_l\exp(-3\alpha j_l/4)\le (4\gamma/\alpha) p^{j_l/2}$.
This estimates the joint event of waiting and eventually progressing. It does not condition on future progress.

**Iteration.** Put $E=\{T\le S<\infty\}$ and $Y_i=\sum_{k=i}^{T-1}\mathbf1_{\{C_k\le B\}}$. For $0\le i\le T$ we claim

$$
\mathbb E[\mathbf1_E\exp(\gamma Y_i)\mid\mathcal F_i]\le1.
$$

Use backward induction. At $T$ this is immediate. At an expensive instant, $Y_i=Y_{i+1}$, so the tower property suffices. At a cheap instant $i<T$ the event $E$ requires $X<\infty$. If $i+X=j<T$, then $Y_i\le j-i+Y_j$, and $\{i+X=j\}$ is $\mathcal F_j$-measurable. Apply the induction hypothesis at $j$ and sum over $j$. If $T\le i+X<\infty$, simply use $Y_i\le T-i\le X$. In all cases the resulting upper bound is the waiting-time expectation just proved.

Finally let $\tau<T$ be the first cheap instant, a bounded stopping time by the cost estimate. On $E$ the target is unreached at $\tau$ and $Y_\tau\ge T/2$. The conditional estimate at $\tau$ gives

$$
\Pr(E)\le e^{-\gamma T/2}\Pr(S>\tau).
$$

On $\{S>\tau\}$ simultaneous failure of the pending links prevents delivery, so $\Pr(S=\infty)\ge\delta\Pr(S>\tau)$. This proves the lemma.

## Application to the first bit

Let $Q$ be cycle rank, let $A,B'$ be seed layouts with the same marked induced one-ball histogram, and write $F_t$ for the expected fraction reached within $t$ open steps. We use $B'$ to distinguish the second seed set from the constant $B$ in the lemma. Suppose $Q=O(\ln N)$ and
$F_t(A)-F_t(B')\ge 1/2-O(\ln N/N)$ on a connected simple graph with $p=1/2$. For an edge $e$ between nonseeds in layout $A$, let $T_e$ be the first time either endpoint is reached from $A$. Write $E'$ for all these edges. As in the original arrival count, $T_e$ does not depend on the state of $e$, and distinct arrivals after step one can be charged to distinct open last edges. Since $F_1(A)=F_1(B')\le F_t(B')$,

$$
N/2-O(\ln N)\le N(F_t(A)-F_1(A))
\le\tfrac12 \sum_{e\in E'} \Pr(T_e\le t-1).
$$

This implies $|A|=O(\ln N)$ by connectedness and $\sum_{e\in E'}\Pr(T_e=\infty)=O(\ln N)$. To represent $T_e$, identify all seeds as the source and the endpoints of $e$ as the target. Erase loops. The minimum distance is preserved by taking the last departure from a seed and the first encounter with either target endpoint. The new rank is at most $Q+|A|-1$. Retain only the union of simple terminal paths and suppress degree-two internal vertices into weighted links. Distinct links use disjoint edge sets and a link of length $j$ succeeds with probability $2^{-j}$. If the reduced graph has $v$ vertices and $m$ links, then $2m\ge3(v-2)+2$ and $m-v+1\le Q+|A|-1$. Hence $m\le3(Q+|A|-1)+1$ uniformly in $e$.

Take $T=\lfloor(\log_2 N)/2\rfloor$ and $t'=\min(t,T)$. A common $K$ now suffices for every edge and all large $N$. Every arrival strictly after $T$ has a distinct last edge with $T\le T_e<\infty$. The lemma gives

$$
N(F_t(A)-F_{t'}(A))=O((\ln N)N^{-\gamma/(4\ln2)})=o(1).
$$

Truncating the second layout can only reduce its coverage. The estimate is in expected vertex counts, before dividing by $N$.

## A direct lower bound without the variational limit

This additional deduction uses the two local inequalities and their arithmetic certificates from Theorem 7 of the disclosure manuscript. It does not require the block-joining argument for the converse in Proposition 4. The numerical margin in the local inequalities and the deadline reduction are distinct issues.

Take a minimum-rank witness at width $2\varepsilon=1/2-\lambda\ln N/N$ for fixed $\lambda\ge0$. Such a witness has $Q=O(\ln N)$ by the elementary positive-surplus construction in Proposition 4. The preceding estimate allows truncation to $t'$ with count loss $o(1)$. Also $NF_{t'}(B')=O(\ln N)$ since $NF_t(A)\le |A|+|E|/2$.

In a spanning tree take the minimal subtree containing the seeds of $A$ and both endpoints of every omitted edge. These specified vertices and the branching vertices together have total degree $O(\ln N)$ in this subtree by the degree sum. For an edge between unspecified degree-two vertices, closing the two outer subtree edges isolates both endpoints from the seeds with probability $1/4$. Outside the subtree, a tree edge not directly incident to it is isolated from all seeds by closing its preceding edge. The failure sum above therefore gives a core with $O(\ln N)$ vertices and $O(\ln N)$ edges, including all omitted edges, to which all but $O(\ln N)$ vertices attach as pendant leaves. In detail, the vertices lying one step outside the subtree that have children are at most as numerous as the deeper edges, and all vertices at depth at least two outside the subtree are also accounted for by these edges.

Consider parents with at least $\sqrt N$ pendant leaves. They account for $N-o(N)$ leaves. None is seeded in $A$, since the original arrival estimate bounds the number of edges touching $A$ by $O(\ln N)$. Their leaves outside the core are unseeded in $A$. Reapplying the arrival estimate at $t'$ shows that each such parent has failure probability by $t'-1$ at most $O((\ln N)/\sqrt N)$. Closing all its core edges forces failure. Each therefore has core degree $\Omega(\ln N)$, and there are only boundedly many such parents. Choose one, $h$, with $P\ge c_0 N$ pendant leaves outside the core for some constant $c_0>0$. The same arrival estimate gives $\Pr(D_A(h)>t'-1)=O((\ln N)/N)$.

No vertex of degree at least $\deg h$ has a seed of $B'$ within $t'-1$ steps. Otherwise an open shortest route followed by a further edge would give an expected count of at least $(\deg h-T)2^{-T}$ in $B'$, contradicting the logarithmic bound. The histogram therefore excludes seeds of $A$ within one step of $h$ as well. Thus the block hypotheses hold, including $t'\ge3$ and the required distance at least two from $A$.

Delete the $P$ unmarked leaves. Only unmarked one-balls disappear or change, and the one-ball at $h$ remains unmarked in both layouts. The rank $Q$ and exponent $L=-\ln\Pr(D_A(h)>t'-1)$ are unchanged. Each removed leaf contributes $-e^{-L}/2$ to the surplus before removal. Omitting $h$ itself costs at most $1/2$. Hence the stripped block has surplus

$$
D_*\ge -\lambda\ln N+(c_0/2)Ne^{-L}-1/2-o(1).
$$

The unrounded last step of Theorem 7 uses $\kappa=\ln(4/3)$, the coefficient $1.332$ from its scalar inequality, and $L\le\sum_{v\in U}\ell(s_v,r_v)$. Consequently

$$
Q\ge aL+bD_*,
\qquad a=\frac{12}{25\ln(4/3)}+\frac{333}{250}=3.0005085584\ldots,\quad b=\frac{26}{19}.
$$

Since $aL+(bc_0/2)Ne^{-L}\ge a\ln N-O(1)$ by minimization over $L$, the actual finite-size witness satisfies

$$
Q_N(\lambda)\ge (a-b\lambda)\ln N-O(1).
$$

The exact coefficient $a$ is inherited from the previous arithmetic proof. The small difference $a-3$ gives no bound on possible losses from a logically invalid step. Conversely, the new truncation error is $o(1)$ in counts and takes away none of the leading coefficient.

**Updated consequence.** The same proof applies to [the improved block inequality](strengthen.md) without changing the deadline estimate. Substituting $a_{\rm lo}=164/125+249/(500\ln(4/3))$ and $b=251/190$ in the last minimization gives

$$
Q_N(\lambda)\ge\left(a_{\rm lo}-\frac{251}{190}\lambda\right)\ln N-O(1),
\qquad a_{\rm lo}>3.043077.
$$
