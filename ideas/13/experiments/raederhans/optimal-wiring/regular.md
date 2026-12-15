# Certified intervals for regular optimality

This note starts from the log-message charge proposed in [PR 2, Section 4](https://github.com/raederhans/collective-decision-lab/blob/70cbe1a5db12d6d23ca7cad88708234f936a0e8c/ideas/13/experiments/raederhans/pr1-audit/REPORT.md). The normalization, interval proof and local obstruction below address selected intervals of the conjecture. Use the definition and graph reductions in [Networks, revision cc8b435](https://github.com/raederhans/collective-decision-lab/blob/cc8b435fcb388467958d8561fac3e2c64759df75/study/diffusion13/extrema/Networks.pdf), especially Theorem 1.

## Statement

For each listed integer $d$ and every real $p$ in the corresponding set, let $z$ be the root strictly below one of $z=1-p+p z^{d-1}$. Then

$$
M_p(d/2-1)=1-z^d .
$$

| $d$ | Certified $p$ |
|---|---|
| 3 | $[0.699,0.85]$ |
| 4 | $[0.5115,0.75]$ |
| 5 | $[0.402,0.66]$ |
| 6 | $[0.331,0.61]$ |
| 7 | $[0.281,0.56]$ |
| 8 | $[0.244,0.55]$ |

These are sufficient regions only. At $p=1/2$, $d=5,6,7,8$, the respective values rounded to 12 decimal places are 0.952493527648, 0.980503803338, 0.991189603591 and 0.995827491274.

All $d$-regular connected simple bases attain the survival optimum on the covering tree. These are the only optimizing bases. No finite rooted network attains the rooted supremum. See the [companion stability argument](stability.md) for consequences for near-extremizers.

## Edge reduction and stationarity

Take the least fixed point of directed failure messages starting at $r=1-p$. A nonroot message is $r+p\prod_j x_j$ over incoming messages other than the reverse edge. Messages from the root remain $r$. The product $f$ of incoming messages at a nonroot lower bounds its true failure probability by the path-deletion and Harris argument in the earlier paper. Set $f=0$ at the root. The same products give exact failure on a rootless universal cover by finite-depth independence and decreasing convergence.

On each edge write $x,y$ for the messages entering its two endpoints, and put
$x=r+ps,\ y=r+pt$. The endpoint failure products are $f=xt,\ g=ys$. It suffices to consider the square $0\le s,t\le1$. Put

$$
F=z^d,\qquad q=p z^{d-2},\qquad
\lambda=1-\frac{d q}{1+q},\qquad
c=F+\frac{F(-\ln F)}{\lambda},\qquad Q=\frac{2(c-F)}d.
$$

The verifier checks $0<F<c<1,\ \lambda>0$. Write $h(f)=(c-f)_+/(-\ln f)$ for $0<f<1$, extended by zero at both endpoints. With $a=-\ln x,\ b=-\ln y$, the assertion checked below is

$$
E(s,t)=a h(f)+b h(g)\le Q,
$$

with equality only at $s=t=z^{d-1}$. There $x=y=z$, $f=g=F$ and $E=Q$. The two partial derivatives agree by symmetry. In the smooth region $h'=(h/f-1)/(-\ln f)$, so at this point the first one is

$$
-\frac{p}{z}h(F)+\frac{z+p z^{d-1}}{d}\left(\frac{h(F)}F-1\right)=0
$$

by $h(F)=F/\lambda$. This proves exact stationarity independent of numerical root enclosures.

At each nonroot the sum of incident charges equals $(c-f)_+$. Since $1-f\le 1-c+(c-f)_+$, summing yields the supporting line $M_p(\rho)\le1-c+Q(1+\rho)$ for every $\rho\ge0$. At $\rho=d/2-1$ its value is $1-F$. Equality for the supremum follows by taking the universal cover of $K_{d+1}$ in Theorem 1 of Networks. In any connected rootless maximizing base every oriented message is $z$ by the equality case on every edge, so all vertices have degree $d$ by the product formula. In a rooted graph some message is $r<z$, precluding equality.

## How to check the continuous inequality

Run [regular.py](regular.py) with Python 3 and assertions enabled. The script exhausts boxes in $(s,t,p)$. For point values of $p$ only $(s,t)$ vary. Each box retires by one of three criteria. They concern possible **global maximizers for fixed $p$**. A strict derivative test is sufficient even if no direct estimate on the value at that box was obtained.

1. **Value.** For $f\in[f_-,f_+]$, $x\ge x_-$, use $a h(f)\le(c_+-f_-)_+\min(1,(-\ln x_-)/(-\ln f_+))$, using just the first factor if the log denominator has no positive lower bound, and zero for $f_+=0$. This follows from $f\le x$. Sum both orientations and compare strictly with the lower bound on $Q$. Boundary or clipping points can retire only by this rule.
2. **Gradient.** On an interior box with $0<f,g<c$, set $U=-\ln s,\ V=-\ln t,\ L=a+V,\ M=b+U$, $h=h(f), k=h(g)$. Differentiation gives
$$
 E_s=\frac{b(k-g)}{sM}-\frac{p(Vh+af)}{xL}.
$$
The other partial interchanges endpoints. If either excludes zero there can be no global maximizer on this box. The centered version below tests additional linear combinations of these partials.
3. **Hessian.** Take the rectangular hull of the box in $(s,t)$ and **all** possible centers $(z^{d-1},z^{d-1})$ for this $p$ interval. Require $0<f,g<c$ on the entire hull. Write $u=h'(f),v=h'(g)$ and $A=h''(f),B=h''(g)$ where $h''(f)=(2h'(f)-h(f)/f)/(f(-\ln f))$. The entries are
$$
 E_{ss}=a A (pt)^2-2(p/x)u(pt)+h(p/x)^2+b B y^2,
$$
$$
 E_{st}=a A(pt)x+b B(ps)y+p((a-1)u+(b-1)v),
$$
and $E_{tt}$ by interchange. If both diagonal upper bounds are negative and their product exceeds the squared maximum absolute mixed entry, the function is strictly concave throughout the hull. Stationarity then makes the center uniquely optimal there.

The continuous function on the closed square has a maximum. These three tests exhaust it, so the symmetric point is its only maximizer. The verifier bisects the parameter range when its width times a tuning ratio exceeds the current square side, otherwise trying the three tests before subdividing the square into four as needed. Only one of a pair of reflected squares is retained. The exact reflected volume is compared with the volume of the input domain. At fixed $p$ the comparison is of areas. The depth guard aborts on failure.

The six full interval runs certify 95,307 boxes by value, 91,392 by gradient and 3,015 by Hessian, counting each reflected pair once. The greatest depth is 36, below the guard of 48. The six additional single-probability runs only report tighter decimal values at selected parameters.

### Centered gradient test

Near the lower ends of these ranges one Hessian eigenvalue at the symmetric point can be very small. Separate interval evaluation of the two gradient components loses the correlation between their variations. A linear combination can cancel most of the variation in the direction of higher curvature.

Enclose the four inputs $(s,t,p,c)$ independently on the current box, allowing $c$ to vary over its certified interval. The gradient test is only attempted when all these inputs give $0<f,g<c$ and interior $s,t$. Denote this rectangle by $B$ and let $w_0$ be its midpoint rounded down to the internal grid in each coordinate. For fixed real weights $m,n$ write $J=mE_s+nE_t$. The mean value theorem gives, for each $w\in B$,

$$
 J(w)\in J(w_0)+\sum_{i=1}^4(m[E_{si}]\,(B)+n[E_{ti}]\,(B))(B_i-w_{0i}).
$$

Brackets enclose derivatives throughout $B$. If this interval excludes zero then all stationary points for fixed $p,c$ are excluded. The code tries both coordinate projections and the two rows of the adjugate of the entrywise midpoint of the interval Hessian in $s,t$. The weights are constants on the box. Their choice affects only efficiency. No matrix inversion, nonsingularity hypothesis or numerical root finder is needed.

For reproducibility, use $E_s=aupt-hp/x+bvy$ and interchange endpoints for $E_t$. In this formula and the following display $u=h'(f),v=h'(g),A=h''(f),B'=h''(g)$ as in the Hessian rule. Holding $s,t,c$ fixed, set $X=s-1,\ Y=t-1,\ f_p=Xt,\ g_p=Ys,\ a_p=-X/x,\ b_p=-Y/y$. Differentiation gives

$$
 E_{sp}=(a_pu+aAf_p)pt+aut-u f_p p/x-h/x^2+(b_pv+b B'g_p)y+bvY .
$$

Here $\partial_p(p/x)=1/x^2$. The remaining parameter derivative follows from $\partial_c h(f)=1/L$ and $\partial_c h'(f)=1/(f L^2)$,

$$
 E_{sc}=\frac{apt}{fL^2}-\frac{p}{xL}+\frac{by}{gM^2}.
$$

The $t$ derivatives follow by interchange. The test works even if the center's $p,c$ are off the prescribed curve because all derivatives are taken on the same larger rectangle.

### Endpoint bounds in the probability parameter

The nontrivial root satisfies $p(1+z+\cdots+z^{d-2})=1$ and decreases strictly with $p$ in the ranges used. Bisection uses the exact sign after clearing $(1-z)$ and all denominators. Consequently $F,z^{d-1}$ and $q=1/(1+z^{-1}+\cdots+z^{-(d-2)})$ decrease. Thus $\lambda$ increases. The code verifies $\lambda>0$ and $-\ln F>1$ at each endpoint. On this range $F(-\ln F)$ increases with $F$. Hence $c$ and $Q$ decrease with $p$. Taking the hull of the two endpoint enclosures throughout each slab is valid.

### Arithmetic

Grid scale $P=2^{96}$ is used for intervals. All products and divisions round lower endpoints down and upper endpoints up. The interval division requires strictly positive denominator. For $-\ln w$ with a positive grid endpoint $w$, first double at most 96 times into $[1/2,1]$, obtaining $W$. Write $T=(1-W)/(1+W)\le1/3$. Use $2\sum_{j=1,3,\ldots,63}T^j/j$ plus one copy of $\ln 2$ per doubling, using the same series for $\ln 2$. The series tail is at most $9/(4\cdot65\cdot3^{65})<1/P$. In grid units, downward errors for $T,T^2$ are at most one and two. An odd power known within three units yields the next within $3/9+2/3+1<3$. Each division loses at most four units including its input error. Thus 400 units cover one series and $400\cdot97$ cover a complete logarithm. The emitted decimal bounds are integers in units of $10^{-15}$.

### Local obstruction

For $d=4$ the eigenvalue $E_{ss}-E_{st}$ in the antisymmetric direction at the stationary point is strictly positive at $p=0.511456$ and strictly negative at $0.511457$, with scaled enclosures $[6231007562,6231007563]$ and $[-7968192965,-7968192964]$. Thus the unmodified symmetric charge inequality fails at the first parameter. The sign test alone yields neither a graph counterexample nor a global threshold or uniqueness of a crossing.
