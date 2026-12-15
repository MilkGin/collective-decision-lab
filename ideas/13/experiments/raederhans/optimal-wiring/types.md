# How many equitable types beat the alternating tree?

This is an integer verification of a restricted optimization question
suggested by PR 2 at `70cbe1a`. Its five-type candidate and slope are
used as inputs. The enumerator and upper-bound test are new. The
tree objective and its rooted interpretation are those of PR 1 at
`cc8b435`. The claims here concern the specified classes. See [unbounded.md](unbounded.md) for removal of the degree restriction in the four-type theorem.

## Statement

Open edges independently with probability one half. A connected internal
component has at most $k$ equitable types if there is a partition into at
most $k$ nonempty classes such that the number of neighbors of type $j$
at a vertex of type $i$ depends only on $i,j$. Degree bounds below refer
to the internal graph. Components may choose their own partitions.

For mixtures of such components, average the universal-cover survival
probabilities with weights proportional to their orders. Impose mean
internal degree at most four over the mixture. Write $S_{36}$ for the
alternating degree-three, degree-six tree value and $S_F$ for the five-type
value specified below.

1. With at most four types and maximum degree eight, the sharp supremum
   is $S_{36}$. For sequences approaching it, all but a vanishing
   fraction of the vertices are in alternating components.
2. With at most five types and maximum degree six, the sharp supremum is
   $S_F$. For sequences approaching it, all but a vanishing fraction of
   the vertices are in components with the specified five-type table
   up to relabeling.
3. Thus the fewest equitable types per component sufficient to exceed
   $S_{36}$ under the degree-eight restriction is exactly five.
   This does not give the five-type optimum at maximum degree eight.

The same statements hold for limiting mean success in rooted graphs
with $m$ nonroots, at most $2m$ edges and $o(m)$ root edges. For this
interpretation, finite attainment is not claimed.

## Exceptional tables and strict comparison

For the alternating case, every neighbor of a degree-three site has
degree six and conversely. The five-type table, in order L, A, Q, D, E, is

$$
N=\begin{pmatrix}
0&0&0&1&2\\
0&0&0&0&3\\
0&0&3&1&0\\
3&0&2&0&0\\
1&5&0&0&0
\end{pmatrix},\qquad
w=(3,10,2,1,6).
$$

Both exceptions have mean degree four by balance. The five weights are
primitive proportions. A 22-vertex simple graph is impossible, since
two Q vertices cannot each have three Q neighbors. Doubling the weights
allows a 44-vertex simple realization. See `crossing.py` for the
construction and the exact comparisons
$0.855 < S_{36} < 0.855015 < S_F$. In particular the primitive
weights should not be interpreted as the size of a simple base.
Also, grouping C, F and G of the seven-type base in PR 1 would not be
an equitable coarsening. F has no D neighbor whereas C and G do.

## Enumeration

Run from this directory, using a C++17 compiler and at least 32-bit
`int`. The verifier takes no external inputs.

~~~sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic types.cpp -o types
./types
python -B crossing.py
~~~

Enumerate $k=1,2,3,4$ with $D=8$ and $k=5$ with $D=6$. For each
nonnegative integral neighbor table $N=(n_{ij})$ retain row sums
$1\le d_1\le\cdots\le d_k\le D$. Isolated vertices have zero survival
and adjusted score $4\sigma<0.855$ and need no enumeration. Any other
connected component admits a labeling with sorted degrees. The table
has symmetric off-diagonal support, and a positive weight vector must
satisfy $w_i n_{ij}=w_j n_{ji}$.

The code first enumerates all subsets of the $\binom k2$ unordered
type pairs. For entries on this support, both directed counts range
independently over all positive integers subject to off-diagonal row
sum at most $D$. All other off-diagonal entries vanish. Starting with
weight one at the first type, add any unreached type $j$ adjacent to an
already assigned type $i$. Multiply the previously assigned weights by
$n_{ji}$ and set the new weight to the previous $w_i$ times $n_{ij}$.
Failure to reach all types rules out connectivity. In a connected
support the weights are unique up to scale. Checking all pairs now
tests consistency exactly. Diagonal entries play no role in balance
and are uniquely determined by the subsequently enumerated row sums.
Not every formal table need be realized. Including extra formal tables
is safe for upper bounds.

The counts are of matrices, not of isomorphism classes.

| $k$ | $D$ | Balanced, connected | Exempt | Largest round used by any other matrix |
|---:|---:|---:|---:|---:|
| 1 | 8 | 8 | 0 | 8 |
| 2 | 8 | 750 | 1 | 8 |
| 3 | 8 | 94,696 | 7 | 9 |
| 4 | 8 | 17,856,731 | 63 | 12 |
| 5 | 6 | 155,739,706 | 2 | 15 |

For $k\le4$ only the alternating forms are exempt from the numerical
test. For $k=5$ the only exemptions are the table above and the
simultaneous swap of the two degree-three types. The four-type count
differs by 1,000 from the text in PR 2. Recounting with its own C
enumerator, skipping just the objective evaluation after counting,
also gives 17,856,731.

## Integer upper bound

Put $W=\sum_i w_i$, $\bar d=\sum_i w_i d_i/W$ and
$\sigma=1675595/10^7$. For a table of survival $S$, test the score
$S-\sigma(\bar d-4)$. For every nonexempt table the checker certifies
a strict upper bound of $0.855$ if $k\le4$ and $0.855015$ if $k=5$.

For each allowed arc, start the failure message $z_{ij}$ at $1/2$
and iterate simultaneously

$$
z'_{ij}=\frac{1+\prod_h z_{hi}^{n_{ih}-\mathbf1_{h=j}}}{2}.
$$

This is the failure through an incoming edge when success is forced at
the boundary of the tree of nonbacktracking walks. The iterations
increase and the mean failure from the site products increases to
$1-S$ by independence on the tree and continuity of probabilities.

Represent lower bounds for these messages by integers $Z_{ij}$ in
scale $P=2^{26}$. Round zero has site product $P/2^{d_i}$ and the
first message update $P/2+P/2^{d_i}$ is exact. Subsequently compute
each scaled site product $T_i$ starting from $P$, multiplying by
$Z_{hi}/P$ with multiplicity $n_{ih}$ and flooring after every
multiplication. Use

$$
Z'_{ij}=P/2+\left\lfloor\frac{P T_i}{2Z_{ji}}\right\rfloor.
$$

Indeed $T_i/P$ is no larger than the product of the represented
incoming factors. Dividing by the positive represented reverse factor
removes exactly one such factor from that upper comparison. Monotonicity
of the remaining product preserves the lower bound after every round.
The test for a cap $b/10^7$ is precisely

$$
10^7\sum_i w_i T_i >
P\left[(10^7-b)W-1675595\left(\sum_i w_i d_i-4W\right)\right].
$$

Success in any round certifies the strict bound without a convergence
test. The verifier would fail if any nonexempt table remained
uncertified after 64 updates.

All weights are at most $D^{k-1}\le1296$, so $W\le6480$.
Products in message updates are bounded by $P^2$. The two sides
of the strict test are bounded in absolute value by
$10^7\cdot6480\cdot 2^{26}<2^{63}-1$. Even counting all row choices
before balance, there are at most $495^5$ matrices per run. All these
large quantities use signed 64-bit arithmetic.

## Mixtures and the rooted version

Because the mean degree is at most four, the adjusted average bounds
the unadjusted survival above. The alternating components have adjusted
value $S_{36}$, which in the five-type comparison is below $0.855015$.
Thus in each regime a uniform positive score gap for nonoptimal
components forces their total weight to vanish along any optimizing
sequence. The connected exceptional bases attain the claimed values
in the survival problem.

In the rooted version, for any fixed radius, only $o(m)$ sites have a
root incidence within that internal radius, by the degree bound.
Elsewhere a successful path to the root must reach the radius boundary.
Deleting previously visited vertices along each simple path, applying
positive association to decreasing branch-failure events and then
retaining only the immediate reversal exclusion bounds success from
above by its tree value at that depth. There are only finitely many
tables, so convergence with increasing depth is uniform over this
list. First let $m$ diverge, then the radius. This gives the same
mixture upper bounds and the same necessity statement. To see
sharpness, apply the high-girth lifting and sparse root installation
construction in PR 1, `structure.tex`, to the exceptional base.
Each internal lift preserves its type table, and budget-padding root
leaves are isolated internal vertices of vanishing weight.
