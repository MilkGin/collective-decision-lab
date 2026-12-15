# A degree-dependent certificate at mean degree four

**Proposition.** For every real $0.5087\le p\le0.5115$ the rooted optimum is $M_p(1)=1-z^4$, where $z=(\sqrt{4/p-3}-1)/2$. The curve in the budget has a strict corner here. Among connected simple bases under this density bound the covering-tree optimum is attained precisely by the 4-regular bases. No finite rooted network attains it.

This extends the lower end of a sufficient interval for regular optimality. It does not give a necessary condition. We adapt the degree-dependent splitting idea of [the earlier density certificate](https://github.com/raederhans/collective-decision-lab/blob/cc8b435fcb388467958d8561fac3e2c64759df75/study/diffusion13/extrema/density.tex). That certificate was for $p=1/2$ with a nonzero gap to its best example. Here exact contact requires preserving a stationary point as $p$ varies. The simpler degree-independent certificate has a positive second derivative along the antisymmetric direction at $p=0.511456$.

## Edge inequality and its consequences

Use the message comparison and covering-tree construction in the accompanying manuscript. Put $r=1-p$ and

$$
 F=z^4,\qquad q=pz^2,\qquad H=F(1+q)/(1-3q),\qquad
 c=0.81948146-0.059203(p-0.5101),\qquad Q=(c-F)/2.
$$

On an edge write $x,y$ for the two incoming messages. The associated failure products are $f=x(y-r)/p$, $g=y(x-r)/p$, including zero at the root. Put $a=-\ln x$, $L=-\ln f$ for $f>0$. Outside $I=[.035,.238]$ use the charge $(c-f)_+a/L$, extended by zero at $0,1$. Inside $I$ at degree $k$ use

$$
 J_k(f,g)=\frac{c-f}{k}+A_k(f,p)\left(a-\frac Lk\right).
$$

We have $k\ge3$ inside $I$ and $k\ge4$ for $f\le.115$ inside $I$, since $f\ge r^k$. For each $p$ interpolate $A_k$ linearly in $f$ between consecutive rows of [dtable.py](dtable.py). The columns are $10^3 f$ followed by $10^8 A_k$ for $k=3,4,5,6,\ge7$. The five zeros in the degree-four column stand for the exact prescription

$$
 A_4(f,p)=H-\frac7{20}(f-F),\qquad .124\le f\le.138 .
$$

The same formula holds between the five marked knots by linearity. The table was found by linear optimization on finite trial sets of $(f,g,p)$ with the contact formula imposed. Only the listed rational data and the continuous verification enter the proof.

At a site the charges sum to $(c-f)_+$ because $\sum a=L$. We prove

$$
 J_k(f,g)+J_l(g,f)\le Q
$$

using the outside-band convention as applicable. Equality requires $k=l=4$ and $f=g=F$. For $k\ge7$ the charge is affine in $1/k$, so degrees $7$ and the formal limit $1/k=0$ suffice. For both endpoints all degrees are tested independently. The strict tests below, finite in number, imply positive uniform slack $\gamma$ for every edge incident to a root or a nonroot of degree other than four.

For a network with $m$ nonroots, $e$ edges and success $s$, write $u=m(1+\rho)-e\ge0$ and let $N$ count those edges incident to a root or an irregular nonroot. The failure comparison gives
$$
 m[1-F+Q(\rho-1)-s]\ge Qu+\gamma N .
$$
If $D_0$ is root degree and $k_v$ counts all edges at $v$, then $D_0+\sum_{v\ne0,\ k_v\ne4} k_v\le2N$. Using $|k-4|\le3k$ for positive degrees in the degree sum gives $m|\rho-1|\le u+3N$. Thus $M_p(\rho)\le1-F+Q(\rho-1)-\min(Q,\gamma/3)|\rho-1|$. The cover of $K_5$ and the sparse installation construction give the reverse inequality at $\rho=1$. The strict terms exclude any finite rooted optimizer. On a rootless covering tree the failure comparison is exact, and equality at the specified density requires all degrees to be four. Such bases attain the covering optimum by the regular recursion.

## Inverting the messages

Write $h=p/r$ and
$$
 U=\sqrt{r^2+2p(f+g)+h^2(f-g)^2},\qquad x=(r+h(g-f)+U)/2 .
$$
This follows from $x-y=h(g-f)$ and $x(y-r)=pf$. Interchange $f,g$ for $y$. In particular $x\ge r$ by $U^2=(r+h(f-g))^2+4pg$. We have
$$
 a_f=h(1-r/x)/U,\quad a_g=-h/U,\quad
 a_{fg}=h^2(r+h(f-g))/U^3,\quad
 a_{gg}=h^2(r+h(g-f))/U^3,
$$
$$
 a_{ff}=-h^2(1-r/x)\left(\frac{r}{xU^2}+\frac{r+h(f-g)}{U^3}\right).
$$
The signs of $a_f,a_g$ hold on the whole nonnegative square. For $f,g\le.45$ even the formal messages have $r\le x,y\le1$ since $x\le r+.45h$. In this range $r-h|f-g|>0$, $U\ge r$, $|r+h(f-g)|\le U$, $0\le a_f\le1.2$, $a_{gg}\ge0$ and $-4\le a_{ff}\le0$. For the last bound use $h^2(1/4+.512)/r^2<4$.

## Analytic contact

On the central square $[.124,.138]^2$ only the degree pair $4,4$ is treated analytically. There $E=J_4(f,g)+J_4(g,f)$ has $E(F,F)=Q$ and, using $U=2z-r$ at that point,
$$
 E_f=E_g=-\frac14+H\left(\frac1{4F}-\frac p{z^2(1+q)}\right)=0.
$$
Indeed $a=L/4$ there, so the slope derivative contributes nothing. The elementary bounds $.596<z<.604$, $.126<F<.134$, $.180<q<.187$ give $.31<A_4<.38$. On the central square $U>.699$ and both $a_{fg},a_{gg}$ are below $1.65$. Therefore
$$
 E_{ff},E_{gg}\le -\frac{.31}{4(.138)^2}+.38(1.65)-\frac{.7}{4(.138)}<-4,
 \qquad |E_{fg}|\le .76(1.65)+.7(1.05)/.699<2.4 .
$$
Both eigenvalues are negative throughout this square, which contains $(F,F)$. This gives the unique maximum for that pair on the central square.

## The continuous verification

Run `python -B dual.py` alongside `dtable.py` and `contact4.py`, with assertions enabled. It requires only the Python standard library. The verifier partitions $0\le f,g\le1$ at every knot, at $.45$, and at both endpoints. It keeps one representative of each pair of reflected initial rectangles. Every rectangle initially spans the entire closed $p$ interval. The two adjoining rectangles at each band boundary test both one-sided extensions. The surviving offending value can never be dropped by a tie on a face, since the proof uses closed boxes, including their corners. The depth guard is 56 and the actual maximum depth is 24. The final counts are 135,461 direct boxes and 23,333 by interpolation. The precise reflected volume is checked against the original volume.

**Direct test.** On a box $f\in[u,v]$, $g\in[w,t]$ use an upper bound $a_+$ at $(v,w)$, using monotonicity and enclosing the dependence on $p$. In the modified band each $A_k$ is positive, below $1/2$ and nonincreasing in $p$ by the formulas below. Take lower and upper bounds $A_-,A_+$ from the four endpoints of its $(f,p)$ rectangle and use
$$
 J_k\le(c_+-u)/k + A_+ a_+ - A_-(-\ln v)/k .
$$
Here $c_+$ bounds $c$ from above. Outside the band use $(c_+-u)_+\min(1,a_+/(-\ln v))$, dropping the ratio if $v\ge c_+$. This holds for true messages because $f\le x$. Use zero if $v=0$. Sum both orientations and compare strictly to a lower bound for $Q$.

**Interpolation test.** If $0<f,g\le.45$ on the whole box, each fixed pair of charges is smooth up to the faces using the chosen extensions. In particular $f,g<r$ and $f\le x$, $g\le y$ throughout this interpolation box, even for formal pairs. For the function $W=J_k+J_l-Q$, if $-\partial_{ii}W\le K_i$ then adding $K_i t_i^2/2$ gives convexity in coordinate $i$. At any interior point, linear interpolation in that coordinate over length $\Delta_i$ can underestimate $W$ by at most $K_i\Delta_i^2/8$. Applying this successively in all three coordinates gives
$$
 W\le\max_{\rm corners}W+\frac18(K_f\Delta_f^2+K_g\Delta_g^2+K_p\Delta_p^2).
$$
The verifier requires strict negativity. It can take the maximum over degree pairs at each corner separately because the same curvature bounds apply to all pairs. In the central square the prior contact calculation settles the $4,4$ pair. The remaining pairs are covered by maximizing over one side excluding four and the other unrestricted, then reversing their roles. Failed tests trigger bisection.

For the pure $f$ derivative the opposite charge is convex by $a_{gg}\ge0$ and nonnegativity of the coefficients. On $I$ the coefficient $A_k$ is affine in $f$ on each cell and $k\ge3$, so an upper bound on $-\partial_{ff}W$ is
$$
 2+\frac{1}{6u^2}+2\sup(-\partial_f A_k)_+\left(1.2+\frac1{3u}\right).
$$
The code replaces $1/3$ by $.4$ and uses the most negative slope allowed by the outer endpoint enclosures. Outside $I$ write $w=(c-f)/L$. Then $0\le w\le1$ by $-\ln f\ge1-f$, $-w'\le1/L$ and $-w''\le(c+f)/(f^2 L^2)$ by $w'=(w/f-1)/L$, $w''=(2w'-w/f)/(fL)$. Since $a<1$, a valid bound is
$$
 4+\frac3{-\ln v}+\frac2{u^2(-\ln v)^2}.
$$
The extra additive units in `curvature` cover floors. Interchange coordinates for $K_g$.

### The parameter bound

Throughout this paragraph primes denote derivatives in $p$ at fixed $f,g$, with $.508\le p\le.512$, $0<f,g\le.45$. We prove the uniform choice $K_p=1000$. From the formula for $z$,
$$
 z'=-1/[p^2(1+2z)],\qquad z''=-2z'/p-2(z')^2/(1+2z).
$$
Thus $-1.8<z'<-1.7$ and $0<z''<8$. Consequently $F'<0$, $|F'|<1.6$, $0<F''<22$, $-.8<q'=z^2+2pzz'<0$ and $|q''|=|4zz'+2p((z')^2+zz'')|<9$. For $V(q)=(1+q)/(1-3q)$ the bounds on $q$ give $V<2.71$, $0<V_q<21$, $0<V_{qq}<284$. By the product rule $H=FV$ decreases with $|H'|<7$ and $|H''|<170$. Hence each $A_k$ is nonincreasing in $p$ with $|A_k'|<9$ and $|A_k''|<210$, since the only varying knots use $H+.35(F-f)$ and the interpolation weights at fixed $f$ do not depend on $p$.

For the messages use $h<1.05$, $h'=1/r^2<4.2$, $h''=2/r^3<17.3$ and
$$
 U'=(-r+f+g+hh'(f-g)^2)/U,\qquad
 U''=(1+((h')^2+hh'')(f-g)^2-(U')^2)/U .
$$
Using $|-r+f+g|\le.492$ and $U\ge.488$ gives $|U'|<3$, $|U''|<36$, hence $|x'|<3$, $|x''|<22$ and $|a'|<7$, $|a''|<85$. Inside the band $|a-L/k|\le1.12$ since $0\le a<1$ and $L/k\le-\ln(.035)/3<1.12$. The absolute second derivative in $p$ of each charge is at most
$$
 210(1.12)+2(9)(7)+.5(85)<405 .
$$
Outside the band $w\le1$ is affine in $p$ with $|w'|\le1/(-\ln .45)<1.3$, so the analogous bound $2(1.3)(7)+85$ suffices. Finally $|Q''|<11$. The two charges and $Q$ therefore fit the claimed bound.

## Integer arithmetic

Use grid scale $P=10^{24}$, lower floors and upper ceilings. The function `parameters` rounds $z$ down by the integer square root formula and uses the next grid point for its upper bound. Squaring and powering with outward rounding encloses $q,F,H$. The intercept is affine, and both endpoints of $p$ suffice for its extrema. To enclose $a$ from above, `log_message` rounds $x$ down using
$$
 x=\frac{r^2+p(g-f)+\sqrt{r^4+2pr^2(f+g)+p^2(g-f)^2}}{2r}.
$$
The sign of $g-f$ selects the lower numerator endpoint in the linear term. The lower bound is clipped to $[r_{\min},1]$, valid on admissible pairs. On all interpolation cells this is also valid on the entire extended domain.

For $-\ln w$ at a positive grid argument double at most 80 times to reach $W\in[1/2,1]$. Evaluate the series $2\sum_{j=1,3,\ldots,63} t^j/j$ with $t=(1-W)/(1+W)\le1/3$. Add one copy of $\ln 2$ per doubling by the same series. The series tail is at most $9/(4\cdot65\cdot3^{65})<1/P$. In grid units, downward errors on $t,t^2$ are at most one and two. An odd power with error at most three yields the next within $3/9+2/3+1<3$. Each division therefore loses at most four units including rounding. An allowance of 400 units per series covers all 32 terms and the factor two. The code adds 40,000 units for the entire logarithm when an upper bound is required. All strict comparisons, interpolation error checks and the volume tally use integers.

## What the revised verifier checks

The first version checked the noncentral boxes and relied on the analytic argument above for central contact. Its old cap control compared scalars without calling the verifier. The revised `dual.check()` clears the parameter-dependent caches and calls `contact()` before box subdivision. The direct `cover()` entry point also calls `contact()`. The table digest uses SHA-256 on the ASCII serialization of `[P0,C,CP,ROWS]` by Python's `json.dumps` with separators `(',',':')`. It pins the actual integer data independently of source line endings or comments. The digest is `b876a1938a5499dfa9075cdcdd564f56386f572d9bfcd989ab67a297ee655f9e`.

Two exact identities avoid interval overestimation at the unique contact point. At $f=g=F$, $a=L/4$ gives $E=(c-F)/2$. The first derivative formula above simplifies to

$$
4E_f=-1+H\frac{1-3q}{F(1+q)}.
$$

The production formulas `cap_twice` and `h_numerator` encode $2Q$ and $H(1-3q)$ with scales $P$ and $P^2$. Their residuals after subtracting $c-F$ and $F(1+q)$ are affine in each variable separately, including the constant offsets used by the negative controls. Evaluating each residual on a two-by-two tensor grid therefore verifies a polynomial identity. This argument requires the displayed function forms. A replacement of arbitrary degree would require a new degree argument.

The routine `contact4.center_and_interpolation` checks the rational inequalities in the Hessian and parameter-derivative bounds above. In particular the diagonal entries are below $-4$, the absolute mixed entry is below $2.4$ and the upper eigenvalue is below $-1.6$. All estimates hold uniformly throughout the indicated boxes, using $0.508\le p\le0.512$ around the narrower verification interval. The log comparisons use the exponential series through degree 16 and a geometric tail upper bound where needed. Together with stationarity this certifies the central pair analytically with machine-checked arithmetic. The calculus identities, signs, degree argument and graph reductions are human-readable proof steps. They are not formalized in a proof assistant.

For an additional software regression, at $p=25/49$ the exact quantities are $z=3/5$, $F=81/625$ and $H=2349/6875$. This checks the actual enclosures returned for $F,H$ and all five central knots. The adjacent integer-grid probability exercises the unmasked corner calculation. Point checks are additional controls, separate from the uniform inequalities.

### Falsification tests

Run `python -B attack.py` and `python -B mutate4.py` with assertions enabled. The former applies a cap shift of $-10^{-9}$, an $H$ shift of $10^{-6}$ and an altered coefficient table, each time requiring `dual.check()` to fail for the expected reason. It keeps the earlier tests on the seven-degree column and on the large lower-bound example. The latter script changes temporary source copies downstream of the named offset fields and runs the verifier in fresh Python processes. It tests the corner cap, the computed $H$ interval, a marked knot and a one-unit change in the table.

The cap decrease violates the inequality at exact contact. The $H$ shift preserves the value at contact but destroys stationarity. The following strict violation has a rational lower bound. Set $p=25/49$, $x=y=3/5+12/10^8$, $f=g=x(x-r)/p$ and $t=f/x^4>1$. Put $A=H+10^{-6}+(7/20)(F-f)>0$. Then

$$
 E-Q=\frac{F-f}{2}+\frac A2\ln t
 >\frac{F-f}{2}+A\frac{t-1}{t+1}>1.2\cdot10^{-13}.
$$

The first strict inequality uses the positive remaining terms of the inverse hyperbolic tangent series. The last inequality and all domain tests use exact fractions in `attack.shifted_violation()`. This is a counterexample to the altered edge certificate only.
