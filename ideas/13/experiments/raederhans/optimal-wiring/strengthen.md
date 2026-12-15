# A stronger block inequality by matching degree-two supports

This addendum uses the block notation and intermediate inequalities of Theorem 7 of the disclosure manuscript, revision cc8b435. It leaves the two-terminal argument and the edge certificate unchanged. In particular the hypothesis $\operatorname{dist}(A,h)\ge2$ stays in force. All constants given as finite decimals are exact rationals.

**Claim.** At $p=1/2$, every block in the manuscript satisfies

$$
Q\ge a_{\rm lo} L + bD,\qquad
a_{\rm lo}=\frac{164}{125}+\frac{249}{500\ln(4/3)}>3.043077,
\qquad b=\frac{251}{190}.
$$

Consequently $C(\lambda)\ge a_{\rm lo}-b\lambda$. The direct witness argument in [late.md](late.md) gives $Q_N(\lambda)\ge(a_{\rm lo}-b\lambda)\ln N-O(1)$ by substituting these coefficients. For negative $D$ this improves both terms in the original estimate. The earlier estimate remains available when its larger multiplier on positive $D$ helps.

## Notation

Let $A,B$ be the two seed sets, $a=|A|=|B|$, $h$ the distinguished vertex and $t\ge3$ the deadline. A support is an unseeded site adjacent to a seed. Its type $(s,d)$ counts seeded and unseeded neighbors. Let $I$ and $S$ be the support sets of $A$ and $B$ respectively. Their type multisets match. Define $R$ as the component of $h$ after removing $B\cup S$ and $H$ as its component after also removing $A$. Write $q_R,q$ for their cycle ranks, $U=I\cap H$, $d_U=\sum_{v\in U}s_v$, $Y=\{v\in S:d_v\ge1\}$. Let $G$ be the expected number of sites other than $h$ first reached in $B$ at steps two through $t$. Put

$$
\alpha=251/500,\quad \zeta=1-\alpha,\quad
c=0.88,\quad\beta=0.38,\quad b=\alpha/\beta,\quad
\Delta=7/125,\quad f_s=1-2^{-s},\quad W_s=2^{-s-1}.
$$

The new term is

$$
e(s,d)=\Delta\left(\mathbf1_{\{s=d=1\}}-d\mathbf1_{\{s=1,\ d\ge3\}}\right).
$$

## A weighted estimate outside the useful component

We prove

$$
\zeta(Q-q)+bG\ \ge\
\frac{\zeta}{2}(d_U-a)_+
+\sum_{v\in Y}\left[\zeta(d_v/2-1)+bW_{s_v}/2+e(s_v,d_v)\right].
\tag{1}
$$

**Rank.** For each component $J$ after removing $B\cup S$ let $k_J$ count edges from $Y$ to $J$. An edge to $J\ne R$ with $k_J=1$ is a single attachment. Write $Y'$ for the vertices of $Y$ having at least one nonseed edge other than a single attachment. No omitted vertex has a support neighbor. Keep $R$, all vertices in $Y'$, the other components they meet, and all edges joining or lying within these sets. Here the kept graph excludes all $B$ seeds, even when several supports share one. Write $z$ for the number of single attachments at $Y'$ and $r$ for the number of kept connected components not containing $R$. The rank count gives

$$
Q-q_R\ \ge\ \sum_{v\in Y'}(d_v/2-1)+k_R/2-z/2+r.
$$

Indeed, relative to $R$, the edge count after contracting each other component costs one vertex for each such component and each vertex of $Y'$. The cycle rank adds $r$ for the additional connected components. Each support-support edge is counted once in the half-degree sum. An edge to $R$ has another half available. Each other component with $k_J\ge2$ contributes $k_J-1\ge k_J/2$, and each single attachment needs a half subtracted. Ignoring the internal ranks of the contracted components only weakens the bound.

Of the $d_U$ incidences to seeds of $A$, let $u$ end within $R$. Adding their seed endpoints and edges to $H$ gives $q_R-q\ge(u-a)_+$. The rest end in $S$ and contribute to $k_R$, as $U$ has no neighbor in $B$. Thus $q_R-q+k_R/2\ge(d_U-a)_+/2$.

**Gains.** At each external endpoint of a single attachment there is gain at least $1/4$ in $B$ by step two. These endpoints are distinct and none is $h$. For the $z$ singles at $Y'$ this pays the subtraction $\zeta z/2$, since $b/4\ge\zeta/2$. For each omitted support the gain at its $d$ external endpoints pays its entire term in (1) since $bd/4\ge\zeta d/2$ and $\zeta\ge b/8+\Delta$.

Partition $Y'$ by whether a vertex has a nonsingle edge to a component $J$, including $R$.

1. If it does, choose one such edge and group by the external endpoint $y$. This endpoint has no seed neighbor, differs from $h$ by the block distance constraint on $B$, and has not been used for a single attachment. For a group write $p_j=f_{s_j}/2$ and $P_j=\prod_{\ell\ne j}(1-p_\ell)$. Counting exactly one successful branch gives gain at $y$ of at least $\sum_j p_jP_j$ by step two. At support $j$ the gain by step three is at least $W_{s_j}(1-P_j)$ by closing its seed edges, using another incoming branch and the edge back from $y$. All required branches use disjoint edges even if their seeds coincide. Since $p_j\ge W_{s_j}$, each group pays the **full** sum of its $W_{s_j}$. Thus each member has $bW_s/2$ available beyond its baseline $bW_s/2$.
2. Otherwise it has $k\ge1$ support neighbors and all other nonseed edges are single attachments. Gain at this support by step two is at least $2^{-s}[1-(3/4)^k]$ by disjoint two-edge routes. This pays the baseline $W_s/2$ before multiplication by $b$. If any one neighbor has at least two seeded neighbors, the gain is also at least $2^{-s}(3/8)$.

**Paying the correction.** Every $(1,1)$ support needs an additional $\Delta$. The omitted ones have already been paid. A group member in case 1 can pay its own charge since $b/8>\Delta$. In case 2 the unique nonseed neighbor $w$ is a support.

- If $s_w\ge2$, the gain at the requesting site itself exceeds its baseline by at least $1/16$ before multiplication by $b$.
- If $s_w=1$ and $d_w\ge3$, the subtraction $\Delta d_w$ at $w$ covers all such requests.
- If $s_w=1$ and $d_w=2$, inspect its other nonseed neighbor. A nonsingle edge to a component places $w$ in case 1, providing $b/8$ spare. A second support neighbor gives $w$ gain at least $7/32$, hence $3b/32$ spare after weighting, enough for two requests since $3b/64>\Delta$. A single attachment makes the pair and its attached component a separate kept component.
- If $s_w=d_w=1$, the two sites themselves form a separate kept component.

In either separate-component case the $\zeta r$ term provides $\zeta>2\Delta$ per such component. Each contains at most two requests. All resources were counted at most once, proving (1).

## Combining the estimates

As in Theorem 7, let $i_v$ indicate adjacency to $h$ and write $\gamma_v$ for the actual root-edge charges at support $v$ of $A$. The coverage estimate of that theorem gives

$$
\alpha Q\ge b(D+G)+b(1-c)a+
\sum_{v\in I}\{\alpha(s_v+i_v)+b(f_{s_v}-\gamma_v)\}.
$$

Combine with (1). The terms $b(1-c)a+\zeta(d_U-a)_+/2$ pay at least $b(1-c)d_U$ because $b(1-c)\le\zeta/2$. Match $I$ to $S$ by type. For sites outside $U$, the combined costs can be dropped. Indeed $\alpha i+b(f_s-\gamma_v)\ge0$ by $\gamma_v\le c-2^{-s-i}$. For $d=0$ there is no outside term. For $d=1,2$ any negative outside term is covered by $\alpha s\ge\zeta/2$. For $d\ge3$ the inequality $\zeta(d/2-1)\ge\Delta d$ follows already at $d=3$ and persists by the slope.

Use the unchanged core inequalities
$q\ge L/\kappa-\sum_{v\in U}t_{s_v,i_v}$,
$L\le\sum_{v\in U}\ell(s_v,r_v)$ with
$\kappa=\ln(4/3)$, $t_{s,0}=1,\ t_{s,1}=\min(s,2.41)$,
$2^{-d}\le r\le2^{-i}$ and

$$
\ell(s,r)=-\ln(2^{-s}+f_s r),\qquad
\gamma(s,i,r)=\frac{(s+i)(c-2^{-s}r)\ln2}{-\ln(2^{-s}r)}.
$$

Here $r_v$ is the failure product at $v$ excluding the seed edges and $\gamma_v=\gamma(s_v,i_v,r_v)$. Collecting the terms gives

$$
Q\ge bD+\frac{\zeta}{\kappa}L+\sum_{v\in U} P(s_v,d_v,i_v,r_v),
$$

$$
P=\frac b2s+\frac\zeta2 d+\alpha i+
 b(1-\tfrac34\,2^{-s}-\gamma(s,i,r))-\zeta(1+t_{s,i})+e(s,d).
$$

It remains to show $P\ge M\ell$ for $M=164/125$, all integers $s,d\ge1$, $0\le i\le1$ integral and the permitted $r$. This proves the claim.

## Uniform tails and finite certificate

Put $k=-\log_2r$, $u=\min(s,k)$, $w=|s-k|$. The first two terms of $P$ cover $M\ell$ with room at least

$$
\frac b2(s-u)+\frac\zeta2(d-u)
+M\ln(1+(1-2^{-u})2^{-w})
$$

by $(b+\zeta)/2>M\ln2$. The remaining terms except $e(s,d)$ exceed $-1.1$ using $\gamma\le c-2^{-s-i}$. For $i=0$ substitute directly. For $i=1$ check $s=1,2,3$ and use monotonicity of the resulting lower bound from $3$ on. This settles $s-k\ge2$ since $s\ge2$ there. It also settles $d\ge s+6$, including $s=1$ since $3\zeta-7\Delta>1.1$ and $\zeta/2>\Delta$.

For $s\ge32$ and $k>s-2$, $\gamma\le c(s+1)/(2s-2)\le33c/62$. The remaining terms now exceed $-\zeta$ for both choices of $i$. The displayed room is at least $\zeta$ if $w\ge2$. For $1\le w<2$ use $\zeta/2+M\ln(79/64)>\zeta$, and for $w<1$ use $M\ln(47/32)>\zeta$.

For $1\le s\le31$, $1\le d\le s+5$ run [strengthen.py](strengthen.py) with Python and assertions enabled. On each interval of $r$ use the upper endpoint for $\gamma$ and lower for $\ell$, obtaining upper bounds as in Theorem 7. The script checks all 1,302 integer triples using 1,898 intervals, with maximum depth 9. It bounds logarithms with exact fractions by scaling $x$ into $[1/2,1]$, summing $2\sum_{j=1,3,\ldots,23} t^j/j$ for $t=(1-x)/(1+x)$ and bounding the omitted tail by $2t^{25}/[25(1-t^2)]$. No floating comparisons are used.

## Additional finite checks

The separate script [outside.py](outside.py) tests the stronger intermediate version of (1), before introducing $A$. Replace $q$ by $q_R$ and $(d_U-a)_+$ by $k_R$. This depends only on $B$ and the root. The script takes every connected simple labeled graph on four to six vertices with $h=0$, $B=\{1,\ldots,b\}$ and $\operatorname{dist}(B,h)\ge3$. Relabeling permits this normalization, without removing other symmetries. Four extra cases exercise separate support components and competing requests. Across 3,010 cases including those controls, direct enumeration of 363,088 open-edge states verifies the bound. In 1,307 cases the net correction is positive. The tests do not establish the inequality on arbitrary graphs.
