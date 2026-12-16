# A finite witness for the two-cone bound

This checks one issue raised in section 5, item 11 of PR 2. PR 1 at
`cc8b435` already contains an implicit finite witness in
`study/diffusion13/extrema/upper_check.py`, function `positive_example`.
It uses a slightly looser cutoff. Changing only the multiplicity gives a
finite witness for the published nine decimal places. The calculations
are direct rational inequalities. The construction and argument below
build on PR 1 and are not an independent new graph family.

Take the two cones of `upper.tex` with deadline six, using

$$
s=10^{11},\quad d=240942083966,\quad M=9885167401,\quad
b=2(d+6),\quad n=b(1+M),\quad l=\lceil\sqrt n\rceil.
$$

There are $b$ large arms with $s$ tips per layout each and $bM$ small
arms with five tips per layout each. Each left support is adjacent to
the hub $h$ directly and by $d$ (small arm, six) private two-step paths.
Each right support is adjacent to $y$. Connect the right supports in two
equal classes. In each class index the large supports modulo $d+6$ and
form $M$ batches of small supports with the same indexing. Connect each
small support to the opposite large class using shifts 0 through 5.
Complete between large classes with shifts 0 through $d-6M-1$.
Thus the remaining graph of right supports is simple and bipartite.
Give $y$ and a third hub $w$ each $l$ private two-step paths. Attach
$y$ and $w$ separately to $h$ by paths of length eight. Seed left tips
and the auxiliary tips of $y$ in layout A, right tips and the auxiliary
tips of $w$ in B. The neighbor graph of each paired support is a star
with the prescribed number of rays and isolated tips. The affected
marked one-balls match, including the auxiliary parents and tips.
The hub is two steps from A and beyond deadline from B.

Write $a=2^{-5}, t=(3/4)^6/2$ and

$$
B=1+3at+(7/2-a)/128=271435/262144,
\qquad L_*=-\ln(a+t-at)=\ln(262144/30791).
$$

The arm failure exponent at $h$ uses disjoint edges across arms.
A large arm fails with probability at most $2^{-s}+(3/4)^d/2$, which
is at most $2^{1-s}$ since $d\ln(4/3)\ge s\ln 2$. Therefore

$$
Q=b(3d/2+9M),\qquad L\ge b((s-1)\ln2+M L_*).
$$

To lower-bound the total surplus $D$ outside $h$, let
$\delta=(3/4)^{1000}$. All four parameters $n-1,l,d-6M,s$ exceed 1000.

* In A the other arms activate $h$ by step two except with probability
  at most $\delta$, using one tip and the direct edge in each other arm.
  With $h$ forced, a left support with $j$ tips and $r$ rays fails with
  probability $f=2^{-j}(3/4)^r/2$ and each ray's interior fails with
  probability $1/4+f/3$. All successes arrive by step five. B cannot
  reach these arms. Per large arm together with its $M$ small arms the
  cost of dropping the forcing assumption is at most $(d+1+7M)\delta$.
  Omitting the large term $f(1+d/3)$ costs at most $(1+d/3)\delta$.
* In A the auxiliary tips activate $y$ by time two except with
  probability at most $\delta$. Each large right support has $d-6M$
  edge-disjoint two-step routes from $y$ through large supports, so
  its additional failure probability by time four is at most $\delta$.
  For a small support the event that $y$ and all six large neighbors
  have been reached by these routes fails with probability at most
  $7\delta$. If any of its seven incident cone edges opens as well,
  arrival occurs by time five. Hence activation probabilities at right
  supports are at least $1-7\delta$ (large) and $1-1/128-7\delta$
  (small). Each A tip probability there is at least half its support
  bound, by independence. In B each small support fails at least
  with probability $a/128$ by closing all incident edges. Use one as
  its large counterpart's success upper bound.
* There are $16+4l$ other vertices outside $h$. Each costs at most $3/2$.

Summing the preceding counts gives

$$
D\ge b\left[d/4-s/2-MB-\delta\left(d+1+7M+1+d/3+
7(1+s/2+7M/2)\right)\right]-\tfrac32(16+4l).
$$

Run `python -B finite.py` from this directory. Logarithms are
bounded by 100 terms of $2\sum_{j\ge0}r^{2j+1}/(2j+1)$ for
$r=(x-1)/(x+1)$ and the geometric remainder
$2r^{201}/(201(1-r^2))$. The finite simple graph has
298226111269013818424121 vertices, rank 217030814494136282320752,
$D>10^{12}$ and $Q/L<4.97736802288$. No graph of this order was
materialized. The script checks the final arithmetic, and the graph
construction, independence and probability bounds are proved above.
This one witness supplies the unrestricted upper bound only. It neither
determines the exact unrestricted value nor replaces the sharpness
argument for the family.
