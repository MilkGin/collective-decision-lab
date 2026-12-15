# Research note on the second-order window

This is an optional extension of `rate.tex` for independent review. The article uses only the order of the error. The calculation below suggests an explicit interval for the next coefficient. It does not establish that a second-order limit exists.

Write $x=F_*$, $\tau=1/d$ and $p=\tau\lambda$. Define

$$
 \beta=\frac{8x(1-2x-x^2)}{(1-3x)(5x-1)},\qquad
 \gamma=\frac{(3x-1)^3}{8x^4}
       +\frac{5-10x-3x^2}{2x^2\beta}.
$$

The bounds derived below are

$$
 \gamma-\frac2\beta
 \le \liminf_{d\to\infty} d^2\left(p_-(d)-\frac{\lambda_*}d\right)
 \le \limsup_{d\to\infty} d^2\left(p_+(d)-\frac{\lambda_*}d\right)
 \le \gamma .
$$

The constants are approximately $0.749535$ and $0.897736$. In particular $p=\lambda_*/d$ lies on the nonoptimal side for all sufficiently large $d$.

## Derivative of the regular charge

For this note use $W=-\ln F_d$, $z=e^{-\tau W}$, $Q=\lambda F_d/z^2$, and $q=\tau Q$. Then

$$
 \lambda=\Lambda(W,\tau)=\frac{1-e^{-\tau W}}{\tau(1-e^{-(1-\tau)W})}.
$$

At $u=u_d=F_d/z$ the arguments of $h=h_{c_d}$ in $\Phi(u,v)$ are $F_d\mp(1-p)v-pv^2$. Stationarity in $u$ gives $h/h'=F_dW(1+q)/Q$ at $F_d$. Differentiating $(-\ln t)h(t)=c_d-t$ twice gives $Wh''=2h'/F_d-h/F_d^2$. Consequently the quadratic coefficient $B=\Phi_{vv}(u_d,0)/2$ satisfies

$$
 \frac{B}{h'}=-2\tau W+\frac{2(1-p)}z+\frac{p}{z^2}\frac{h}{h'}
               +\frac{W}{\lambda}(1-p)^2\frac{h''}{h'}
             =(1-q)G(W,\tau),
$$

$$
 G(W,\tau)=\frac2Q-\frac W{Q^2}+2-\tau(2+W)+\tau^2W.
$$

At $(W,\tau)=(-\ln x,0)$ the critical equation gives $W=(1-x)(1-3x)/(2x^2)$ and $G=0$. Direct differentiation yields

$$
 \Lambda_W=\frac{5x-1}{2x(1-x)},\quad
 \Lambda_\tau=\frac{(3x-1)^3}{8x^4},\quad
 G_W=\frac{4(x^2+2x-1)}{(x-1)(3x-1)},\quad
 G_\tau=\frac{5-10x-3x^2}{2x^2}.
$$

Thus $\beta=-G_W/\Lambda_W>0$ and $\gamma=\Lambda_\tau+G_\tau/\beta$. Uniformly over bounded $k$ at $\lambda=\lambda_*+k\tau$,

$$
 B=h'_{c_*}(x)\beta(\gamma-k)\tau+O(\tau^2).
$$

For $k\ge\gamma+\epsilon$ this gives the upper bound by the local quartic argument in `rate.tex`. It suffices to consider bounded $k$ because the article already localizes both endpoints.

## A degree-balanced witness with a third class

Start with $K_{d-1,d-1}$ on classes $L,H$. Add a separate $K_{d-1,d-1}$ with both classes designated $N$. Give each $H$ vertex two distinct neighbors in $N$ so each $N$ vertex is used exactly once. The connected simple graph has degrees $d-1,d+1,d$ on $L,H,N$, respectively, with mean $d$. Its edge fractions on $LH,HN,NN$ are $(1-\tau)/2,\tau,(1-\tau)/2$.

Let $a,b,c,e,g$ denote branch products in directions $LH,HL,HN,NH,NN$ in that order. Here $c$ is a branch variable, distinct from the charge parameter $c_d$. With $X(t)=1-p(1-t)$ their equations are

$$
 a=X(b)^{d-2},\quad b=X(a)^{d-2}X(e)^2,\quad
 c=X(a)^{d-1}X(e),\quad e=X(g)^{d-1},\quad
 g=X(g)^{d-2}X(c).
$$

The contraction and monotone-iteration argument of `rate.tex` applies since the limiting maximum Jacobian row sum is $\lambda_* x<1$. Subtracting the regular iteration and keeping order $\tau$ terms gives

$$
 (a,b,c,e,g)=u_d(1,1,1,1,1)+V_*\tau(1,-1,-1,0,0)+O(\tau^2),
 \qquad V_*=\frac{x\lambda_*(1-x)}{1+\lambda_*x}.
$$

Indeed the degree shifts force $x\lambda_*(1-x)(1,-1,-1,0,0)$ and the limiting Jacobian maps a vector $(A,B,C,E,D)$ to $\lambda_* x(B,A,A,D,D)$.

Set $H_*=h'_{c_*}(x)>0$. An $LH$ edge has symmetric displacement $O(\tau^2)$ and antisymmetric displacement $V_*\tau+O(\tau^2)$, giving charge gain $H_*V_*^2\beta(\gamma-k)\tau^3+O(\tau^4)$. On $HN$ the symmetric displacement is $-V_*\tau/2+O(\tau^2)$. Since $\Phi_{uu}=-8H_*+O(\tau)$ and $B=O(\tau)$, its gain is $-H_*V_*^2\tau^2+O(\tau^3)$. The $NN$ gain is $O(\tau^4)$. These estimates are uniform over bounded $k$. The edge average therefore improves by

$$
 H_*V_*^2\tau^3\left[\frac{\beta(\gamma-k)}2-1\right]+O(\tau^4).
$$

All failures are below $c_d$ for large $d$, so positive gain proves suboptimality of the regular tree by the covering comparison. This holds uniformly on any fixed bounded range with $k\le\gamma-2/\beta-\epsilon$. The lower bound follows. For comparison, the cycle witness of `rate.tex` has symmetric displacement $-V_*\tau+O(\tau^2)$ on each added edge, giving the weaker lower bound $\gamma-4/\beta$.
