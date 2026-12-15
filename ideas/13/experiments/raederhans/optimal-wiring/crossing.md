# A layered obstruction to degree-four optimality

The objective is the average survival probability on the universal covering tree of a finite connected simple graph of mean degree at most four. We use PR 1's covering formula to translate a construction into a lower bound on the rooted optimum $M_p(1)$. The comparisons between covering trees themselves need only branch independence. In particular, no upper-bound certificate is used below.

**Proposition.** Write $S_R$ for survival on the 4-regular tree. Then

$$
S_R(p)<M_p(1)\qquad (0<p\le 0.506759330133).
$$

The comparison of the alternating $(3,6)$ and 4-regular trees in PR 2 is numerically accurate. At their crossing near $0.503412873892$, a single 17-site construction beats both by more than $0.0003101$. The result leaves open whether the set of parameters of degree-four optimality is an interval.

## Witnesses

Each listed row specifies the complete multiset of neighbor types at one site. Weights count sites in a finite simple graph. The script [crossing.py](crossing.py) constructs all edges, rejects loops and duplicates, traverses the graph to check connectivity, and checks each neighbor multiset and the mean degree.

* $R$ and $T$ use $K_5$ and $K_{6,3}$ respectively.
* $F$ is PR 2's five-type design. In order $A,B,Q,D,E$ its rows are EEE, DEE, QQQD, BBBQQ, AAAAAB. Primitive weights $(10,3,2,1,6)$ describe a balanced 22-site quotient. Two $Q$ sites cannot give each other three distinct $Q$ neighbors. Doubling all weights gives a 44-site simple realization, minimal for this matrix by connectedness of the type graph, balance and the primitive weights. Use a clique on the four $Q$ sites. Also, merging the three degree-four classes of PR 1's seven-type design literally would leave nine sites with eight incidences to $D$, not eight with eight. The five-type design is a related redesign.
* $G$ is PR 1's seven-type graph on 89 sites, in the original order.
* $H$ uses the parameters $(b,r,c,j,t,h)=(1,6,2,3,0,0)$ already present in PR 1's search family. In order $B,D,E,Q,F$ the weights are $(6,2,2,4,3)$ and the rows are DEE, BBBQQ, BBBBBB, DFFF, QQQQ. The whole graph has 17 sites and 34 edges. Each $B$ joins both $E$ sites and each $Q$ joins all three $F$ sites. Split the $B$ and $Q$ sites equally between the two $D$ sites.
* The new $L_k$ family begins with four $A$, four $B$, four $D$ and two $E$ sites. Their rows are DDE, DEE, AAB11 and AABBBB, where 1 names the first layer. With zero-based indices, $A_i$ joins $D_i,D_{i+1\bmod4},E_{\lfloor i/2\rfloor}$, and $B_i$ joins $D_i$ and both $E$ sites. Attach two children at every $D$ site, then three children at every site in each intermediate layer. At depth $k$ add a cycle and the matching joining opposite sites. Every layered site has degree four. The core contributes total degree 56 including its eight incidences to layer one. Consequently the mean is exactly four and the order is $14+4(3^k-1)$.

As $k$ increases the fraction of irregular sites tends to zero. We certify specific finite values of $k$ without extrapolating an optimal limiting pattern. In exploratory work we examined the 180 settings of PR 1 at other probabilities, rewired small multigraphs, and varied the depth and branching of additional degree-four layers. Only the selected witnesses enter the proof. No exhaustive search claim is made.

## Exact comparisons

In the following table $x$ denotes the crossing with $R$ unique **within the indicated range**. The last column is an integer $m$ proving $m/10^{12}<x<(m+1)/10^{12}$. Each witness strictly beats $R$ from its range's left endpoint up to $x$.

| Witness | Order | Range | $m$ |
|---|---:|---|---:|
| $T$ | 9 | $[0.5,0.507]$ | 503412873891 |
| $F$ | 44 | $[0.5,0.507]$ | 503898807055 |
| $G$ | 89 | $[0.5,0.507]$ | 503943423621 |
| $H$ | 17 | $[0.5,0.507]$ | 505702188475 |
| $L_2$ | 46 | $[0.5,0.507]$ | 506363087672 |
| $L_3$ | 118 | $[0.5063,0.507]$ | 506703586059 |
| $L_4$ | 334 | $[0.5067,0.5068]$ | 506752075441 |
| $L_5$ | 982 | $[0.50675,0.50678]$ | 506758435774 |
| $L_7$ | 8,758 | $[0.506758,0.50676]$ | 506759330133 |

The intervals of strict advantage overlap. In particular $0.505$ is a useful discriminating example. There $S_T<S_F<S_G<S_R<S_H$, with $S_H-S_R>0.0000939$. At $p=1/2$, $0.855017797457238<S_F<0.855017797457239$ and $S_F<S_G$. At $p=0.50675$ the 334-site $L_4$ already exceeds $R$ by more than $1.8\times10^{-8}$.

## Proof and reproduction

Run `python -B crossing.py` with the standard library. The output fields `interval` and `score_floor_1e15` use scales $10^{12}$ and $10^{15}$ respectively. The arithmetic uses integers and exact fractions throughout.

For a directed type pair $e$, let $I_e$ be the list of incoming directed pairs at its source after deleting one reverse occurrence. For the site $v$, use all incoming pairs $I_v$. Write $P_I(z)=\prod_{i\in I}z_i$. Independence on the tree and decreasing convergence of the events of reaching finite depth give

$$
z_e=1-p+pP_{I_e}(z),\qquad
S=1-\frac1n\sum_v P_{I_v}(z).
$$

The messages are the least fixed point obtained by iteration from $1-p$. Each component decreases weakly with $p$ by coupling. In `bracket`, floor each iterate on scale $10^{22}$ for a lower bound $l$. A trial upper vector is obtained by taking a rounded-down step from $l$ plus 500 scale units and adding a further 500 units. The trial is accepted only if every coordinate is in $[1-p,1)$ and the rounded-down image is **strictly** smaller in each coordinate. Since each trial coordinate is on the same lattice, the exact image is then smaller as well. Monotonicity sandwiches the least fixed point. Substitution bounds $S$ from both sides. No stopping tolerance is needed.

For $p\ge 1/3$ the scalar regular message is $z_R=(\sqrt{4/p-3}-1)/2$ by factoring the cubic. In `reg` an integer square root gives $z_R$ to one scale unit. For $p<1/3$, $S_R=0$ by the same cubic while the rooted star gives $M_p(1)\ge p$. On $[1/3,1/2]$ the function `early` uses 38 dyadic subintervals $[a,b]$ with $S_T(a)>S_R(b)$ proved by the preceding bounds. This covers the lower part of the proposition.

For the table, consider a subinterval $[a,b]\subset[0.5,0.51]$. Let $l$ be the lower enclosure at $b$ and $u$ the upper enclosure at $a$. The checker verifies $u_i<0.7$ for all coordinates. On the box $[0,0.7]^m$, where $m$ is the number of directed type pairs, the message map has Jacobian row sums bounded by

$$
\max_{2\le j\le 5}0.51j(0.7)^{j-1}<3/4 .
$$

Hence its derivative in the fixed-point equation is invertible after subtraction from the identity. The implicit function theorem and uniqueness in this box give differentiable messages on the interior and continuity at the endpoints. Put $t=-z'$. Its entries are nonnegative and at most four, by the row-sum bound and

$$
t_e=1-P_{I_e}(z)+p\sum_{i\in I_e} t_i P_{I_e\setminus i}(z).
$$

Here the sum counts occurrences and each product omits exactly that occurrence. Starting from every entry five, `derivative` takes forty upper-bound steps, substituting $l$ in the subtracted product, $u$ in all other products and $b$ in place of $p$, rounding up. Every iterate bounds the actual $t$ throughout the subinterval. Applying the product rule at the sites gives an upper bound for $S'$. With $z_-$ the lower bound on $z_R(b)$, the regular derivative has the lower bound

$$
S_R'(p)=\frac{4z_R(p)^3}{p^2(1+2z_R(p))}\ge
\frac{4z_-^3}{b^2(1+2z_-)}.
$$

The checker bisects until this lower bound exceeds the competitor's upper derivative bound on every cell. Thus each difference $S-S_R$ decreases strictly on its stated range. Opposite strict signs at the two decimal endpoints prove the printed crossing brackets. The overlap check then proves the proposition. Neither these pairwise crossings nor a sufficient dual upper certificate imply uniqueness of a global transition.
