# 二阶 SSP Runge–Kutta 步内输出的最小多项式次数

[结果与复算](REPORT.md) · [有限判定与证书](FINITE.md) · [文献对照](SOURCES.md)

## 1　主结论与模型

记 $s\ge2$ 为级数，$n=s-1$。固定最优显式二阶 SSPRK$(s,2)$，复用原有各级导数。每个步内输出权重 $b_i$ 是整个 $[0,1]$ 上的一个实多项式。保持连续二阶精度、原步末值及完整 SSP 系数 $n$。记 $D(s)$ 为 $\max_i\deg b_i$ 的最小可能值。

**定理。** $D(s)$ 随 $s$ 非降。对每个 $n\ge1$ 有

$$
\frac{\pi}{2\arctan(n^{-1/2})}-1
\ \le\ D(n+1)\ \le\
\min\left\{n+1,\left\lceil\frac{\pi}{\arctan(n^{-1/2})}\right\rceil-1\right\}.
\tag{1}
$$

更强的渐近结论为

$$
\boxed{\displaystyle \lim_{n\to\infty}\frac{D(n+1)}{\sqrt n}=\pi.}
\tag{2}
$$

下文还给出单侧误差界 $\pi\sqrt n-D(n+1)=O(n^{1/6}(\log n)^{2/3})$。有限级数上不应把式 (2) 四舍五入当成精确值。

[Ketcheson 等，式 (10)–(12)、(28)](https://arxiv.org/html/1605.02429v2#S4.SS5) 给出了这里所用的代数条件。原方法 $A_{ij}=1/n$ 当 $j<i$，其余为零，$c_i=(i-1)/n$。在 $r=n$ 时，$(I+rA)^{-1}$ 为主对角线全 1、下副对角线全 $-1$ 的双对角矩阵。于是对每个 $0\le x\le1$ 恰需

$$
\sum_{i=1}^{n+1} b_i(x)=x,\qquad
\sum_{i=1}^{n+1}(i-1)b_i(x)=nx^2/2,\qquad
0\le b_{n+1}(x)\le\cdots\le b_1(x)\le1/n.
\tag{3}
$$

步末条件 $b_i(1)=1/(n+1)$ 将自动成立。本文只提高权重允许的多项式次数，精度阶始终为二。

## 2　两个等价的概率表示

置 $\mu=nx$，约定 $b_{n+2}=0$。先令

$$
p_0=1-n b_1,\qquad p_j=n(b_j-b_{j+1}),\qquad 1\le j\le n+1.
$$

它们是一个整数变量 $Y$ 的概率。由望远镜求和，式 (3) 等价于 $p_j\ge0$ 和

$$
\sum p_j=1,\quad \mathbb E Y=\mu,\quad
\mathbb E[Y(Y-1)]=\mu^2,\quad \operatorname{Var}Y=\mu.
\tag{4}
$$

反向取 $b_i=n^{-1}\sum_{j=i}^{n+1}p_j$，不增加次数。最后一个方差等式由前面的矩推出。特别地，$x=1$ 时 $\mathbb E[Y(n+1-Y)]=0$，故只有 $0,n+1$ 有质量，步末值随之确定。

另一个表示把次数降低一。由非负性，$b_i(0)=0$。所以

$$
q_j(x)=\frac{(j+1)(b_{j+1}(x)-b_{j+2}(x))}{x},
\qquad 0\le j\le n
$$

在零点按多项式延拓。式 (3) 等价于存在 $Z\in\{0,\ldots,n\}$，其概率 $q_j$ 非负、和为 1，且

$$
\mathbb E Z=\mu,\qquad \mu\,\mathbb E\frac{1}{1+Z}\le1.
\tag{5}
$$

这是因为 $x\sum j q_j=2\sum(i-1)b_i$，且反向公式为

$$
b_i(x)=x\sum_{j=i-1}^{n}\frac{q_j(x)}{j+1}.
\tag{6}
$$

因此 $\deg b_i\le d$ 的可行性等价于 (5) 中全部 $\deg q_j\le d-1$ 的可行性。端点分布由均值唯一确定。概率分布是设计确定性权重的方法，计算步内值时无须随机抽样。

**基准构造。** 令 $B$ 服从参数为 $(n+1,x)$ 的二项分布，取 $b_i=\Pr(B\ge i)/(n+1)$。利用 $\mathbb E B$ 和 $\mathbb E[B(B-1)]$ 立即得到式 (3)，从而 $D(n+1)\le n+1$。

**单调性。** 给定式 (5) 的解和 $1\le m\le n$，在 $n$ 个位置中标记 $Z$ 个，无放回均匀抽取 $m$ 个，令 $H$ 为抽中的标记数。分布是 $q_j$ 的固定线性组合，$\mathbb E H=mx$。用 $\binom zh/(h+1)=\binom{z+1}{h+1}/(z+1)$ 及 Vandermonde 恒等式得到

$$
\mathbb E\left[\frac1{1+H}\mid Z=z\right]
=\frac{n+1}{(m+1)(z+1)}
\left(1-\frac{\binom{n-z}{m+1}}{\binom{n+1}{m+1}}\right)
\le\frac{n}{m(z+1)}.
$$

故 $H$ 满足规模 $m$ 的式 (5)，证明 $D(m+1)\le D(n+1)$。

## 3　构造上界，保持均值的路径谱分布

取整数 $N\ge4$ 满足 $n\tan^2(\pi/N)\le1$。记

$$
\alpha=\pi/N,\quad c=\cos\alpha,\quad a=n/(4c),\quad
x=\sin^2(t/2),\quad 0\le t\le\pi.
$$

令 $J$ 为 $N-1$ 个顶点的路径邻接矩阵，$H=a(2c I-J)$。它的标准正交特征向量和特征值为

$$
v_j(k)=\sqrt{2/N}\sin(jk\alpha),\qquad
w_j=\frac{n(c-\cos(j\alpha))}{2c},\qquad 1\le j,k<N.
$$

所以 $0=w_1<\cdots<w_{N-1}=n$。取 $\phi_k=v_1(k)e^{ikt}$。定义随机变量 $W$ 在 $w_j$ 上的概率为

$$
r_j(x)=|\langle v_j,\phi\rangle|^2.
\tag{7}
$$

内积对第一变量共轭。概率和为 1。把模平方展开，频率为两指标之差，实系数使正负频率配对成余弦，故 $r_j$ 是 $\cos t=1-2x$ 的至多 $N-2$ 次多项式。又 $\langle\phi,J\phi\rangle=2c\cos t$，所以 $\mathbb E W=\langle\phi,H\phi\rangle=nx$。

### 3.1　逆矩阵估计

对 $\tau>1/4$，我们证明

$$
\mathbb E\frac1{W+\tau}
=\langle\phi,(H+\tau I)^{-1}\phi\rangle
\le\frac{\mu+\tau}{(\mu+\tau)^2-\mu}
\tag{8}
$$

由 $\mu-\sqrt\mu\ge-1/4$，分母严格为正。若直接允许 $\tau=1/4$，在 $\mu=1/4$ 时分母会消失。

对任意复向量 $h$ 添上 $h_0=h_N=0$，令 $(Dh)_k=h_{k+1}-h_k$，$0\le k<N$。则

$$
H=aD^*D-\nu I,\qquad
\nu=2a(1-c)=\frac{n\tan^2\alpha\ c}{2(1+c)}\le1/4.
$$

记 $\psi_k=\sqrt{2/N}\cos(k\alpha)e^{ikt}$，$A=\langle\phi,h\rangle$，$B=\langle\psi,h\rangle$。两向量正交，范数平方分别为 $1$ 和 $1-2/N$，故 $|A|^2+|B|^2\le\|h\|^2$。

在边的半整数位置 $k+1/2$ 上，分别用同一正弦和余弦公式定义 $F,G$，包括相位 $e^{i(k+1/2)t}$。这次两个向量都归一且正交，直接对等比级数求和即可。写

$$
u=2\sin(t/2)\cos(\alpha/2),\qquad
v=2\cos(t/2)\sin(\alpha/2).
$$

因 $(D^*F)_k=F_{k-1}-F_k$，得到 $D^*F=-iu\phi-v\psi$ 和 $D^*G=v\phi-iu\psi$。Bessel 不等式于是给出

$$
\|Dh\|^2\ \ge\ |iu A-v B|^2+|v A+iu B|^2
\ \ge\ (u^2+v^2)(|A|^2+|B|^2)-4uv|AB|.
$$

这里 $a(u^2+v^2)=\mu+\nu$，且 $(2auv)^2=n^2\tan^2\alpha\,x(1-x)\le\mu$。利用 $\tau-\nu\ge0$ 并对 $|B|$ 配方，有

$$
\begin{aligned}
\langle h,(H+\tau I)h\rangle
&\ge(\mu+\tau)(|A|^2+|B|^2)-2\sqrt{\mu}|AB|\\
&\ge\left(\mu+\tau-\frac{\mu}{\mu+\tau}\right)|A|^2 .
\end{aligned}
$$

取 $h=(H+\tau I)^{-1}\phi$ 即得式 (8)。

### 3.2　转到原来的整数级点

若 $W=k+u$，$k=\lfloor W\rfloor$，$0\le u<1$，按概率 $1-u,u$ 取 $Z=k,k+1$。整数处直接取该整数。因此

$$
q_\ell(x)=\sum_{j=1}^{N-1}r_j(x)\max(1-|w_j-\ell|,0),\quad 0\le\ell\le n .
\tag{9}
$$

这是固定线性变换，保持均值和次数。所需的倒数矩有一个方便的双移位上界。写 $\tau_\pm=1\pm1/\sqrt3>1/4$，则

$$
\begin{aligned}
\mathbb E\left[\frac1{1+Z}\mid W=w\right]
&=\frac{k+2-u}{(k+1)(k+2)}
\le\frac{w+1}{(w+1)^2-1/3}\\
&=\frac12\left(\frac1{w+\tau_-}+\frac1{w+\tau_+}\right).
\end{aligned}
\tag{10}
$$

交叉相乘后只需 $k[1-3u(1-u)]+3u^3-4u+2\ge0$。首项非负，余项在 $u=2/3$ 取得最小值 $2/9$。

令 $D_\pm=(\mu+\tau_\pm)^2-\mu>0$，正性来自 $\mu-\sqrt\mu\ge-1/4$。将式 (8) 代入式 (10)，通分后有

$$
1-\mu\,\mathbb E\frac1{1+Z}
\ge 1-\frac{\mu}{2}
\left(\frac{\mu+\tau_-}{D_-}+\frac{\mu+\tau_+}{D_+}\right)
=\frac{2(3\mu^2-3\mu+2)}{9D_-D_+}>0.
$$

式 (5) 成立。依次使用式 (7)、(9)、(6) 就能生成实际权重，次数至多 $N-1$。取 $N=\lceil\pi/\arctan(1/\sqrt n)\rceil$，这证明了式 (1) 的上界和 $\limsup D(n+1)/\sqrt n\le\pi$。

## 4　有限次数的一个显式必要条件

取可行次数 $d\ge2$，记 $M=d+1$。由式 (5)、(6) 及 Jensen 不等式，

$$
0\le p_0=1-\mu\,\mathbb E\frac1{1+Z}\le\frac1{1+\mu}.
$$

于是 $g=(1+nx)p_0$ 满足 $\deg g\le M$、$0\le g\le1$、$g(0)=1$、$g'(0)=0$ 及 $g(-1/n)=0$。在零点求导时用到 $q_0(0)=1$。

取 $c=\cos(\pi/M)$，$T_M(\cos t)=\cos(Mt)$，并设

$$
C(x)=\frac{1+(-1)^{M-1}T_M((1+c)x-c)}{2}.
$$

$C$ 在零点有与 $g$ 相同的函数值和导数。故 $h=(g-C)/x^2$ 是至多 $M-2$ 次多项式。在依次增大的 $M-1$ 个点

$$
x_j=\frac{c-\cos((j+1)\pi/M)}{1+c},\qquad 1\le j\le M-1
$$

上，$C$ 的值从 0 开始按 $0,1,0,1,\ldots$ 交替。因此 $(-1)^{j-1}h(x_j)\ge0$。对 $x<0$，以这些点作 Lagrange 插值时第 $j$ 个基函数符号正是 $(-1)^{j-1}$，所以 $h(x)\ge0$。在 $-(1-c)/(1+c)<x<0$ 上 $C(x)>0$，而 $g(x)\ge C(x)$。由 $g(-1/n)=0$ 得 $n\le(1+c)/(1-c)=\cot^2(\pi/(2M))$，即式 (1) 左端。

## 5　匹配的渐近下界

困难在于单独看 $p_0$ 只能给出部分信息。我们同时使用式 (4) 所有概率的非负性和精确方差。下面的证明还给出可代入有限参数的必要条件。

### 5.1　圆上的不等式

积分采用圆上的归一化测度 $dt/(2\pi)$。每个非负的三角多项式 $P$，若次数至多 $m$，则对任意单位复数 $\zeta$，

$$
\int |e^{it}-\zeta|^2 P(t)\ \ge\
\lambda_m\int P(t),\qquad
\lambda_m=4\sin^2\frac{\pi}{2(m+2)}.
\tag{11}
$$

这是 Fejér 首系数不等式。为使所用常数可查，给出短证。非零 $P$ 可写成 $|\sum_{\ell=0}^{m}a_\ell e^{i\ell t}|^2$。事实上，将实际次数为 $r$ 的 Laurent 多项式乘以 $z^r$ 后，非圆周根按倒数共轭配对，圆周根因非负而有偶数重数。每对取一侧，圆周根取一半重数，归一化正的比例因子即可。旋转变量令 $\zeta=1$。Parseval 等式把左侧化为系数列的平方差分和，系数列两端添零。对应矩阵的主对角为 2，两条副对角为 $-1$。代入正弦向量可知最小特征值为 $2-2\cos(\pi/(m+2))=\lambda_m$。

### 5.2　方差给出局部约束

写 $z=e^{it}$，在整圆上取 $x=x(t)=(1-\cos t)/2$，则 $p_j(x(t))$ 是次数至多 $d$ 的非负三角多项式。置

$$
y_j=\min(j/n,1),\quad t_j=\arccos(1-2y_j)\in[0,\pi],\quad z_j=e^{it_j}.
$$

截掉 $j=n+1$ 超出 1 的部分不会增大到 $x$ 的距离。令 $V=y_Y$。对任意非负三角多项式 $R$，记其次数至多 $k$。利用恒等式 $4|x-y_j|=|z-z_j||z-\overline z_j|$，对 $P=R|z-\overline z_j|^2p_j(x(t))$ 应用式 (11)，然后求和，得到

$$
\frac{16}{n}\int R x
\ \ge\ 16\int R\,\mathbb E(x-V)^2
\ \ge\ \lambda_{d+k+1}\int R\,\mathbb E|z-\overline z_Y|^2.
\tag{12}
$$

第一步使用 $\mathbb E(Y/n-x)^2=x/n$。对 $0<t\le\pi/2$，有 $0<x\le1/2$。由半角公式，

$$
|z-z_j|^2
=\frac{4(x-y_j)^2}{(\sqrt{x(1-y_j)}+\sqrt{y_j(1-x)})^2}
\le\frac{4(x-y_j)^2}{x}.
$$

分母至少为 $x+(1-2x)y_j\ge x$。故其期望至多 $4/n$。又 $0\le x-\mathbb EV\le1/n$，且

$$
|z-z_j|^2+|z-\overline z_j|^2
=4-4\cos t\,(1-2y_j).
$$

相减即得 $\mathbb E|z-\overline z_Y|^2\ge 4\sin^2t-12/n$。在其余位置只用非负性。式 (12) 给出统一的有限必要条件

$$
\frac1n\int R x\ \ge\
\lambda_{d+k+1}\int_{0<t<\pi/2}R\left(x(1-x)-\frac{3}{4n}\right).
\tag{13}
$$

### 5.3　让窗口靠近左端

先给最短的极限论证。固定 $t_0\in(0,\pi/2)$，取 $R=((1+\cos(t-t_0))/2)^k$。对固定 $k$，沿 $n\to\infty$ 用式 (13) 及 $d\to\infty$，得到

$$
\liminf_{n\to\infty}\frac{d^2}{n}\ \ge\
\pi^2\,\frac{\int_{0<t<\pi/2} R x(1-x)}{\int R x}.
$$

归一化的 $R$ 随 $k\to\infty$ 集中于 $t_0$，因为任意固定邻域外的底数严格小于邻域内更小区间的最小底数。依次令 $k\to\infty$、$t_0\downarrow0$，右侧趋于 $\pi^2$。取 $d=D(n+1)$，再用第 3 节即得式 (2)。

### 5.4　定量余项

这里同时让中心和次数随 $n$ 变化。对充分大的 $n$，取

$$
m=\left\lceil(\sqrt n/\log n)^{1/3}\right\rceil,\quad
p=\lceil 4\log n\rceil,\quad t_0=4\pi/m,\quad
R(t)=\left|\frac1m\sum_{\ell=0}^{m-1}e^{i\ell(t-t_0)}\right|^{2p}.
$$

此时 $k=p(m-1)$。设 $I$ 为圆周距离 $|t-t_0|\le 2\pi/m$ 的弧。它最终包含在 $(0,\pi/2)$ 中，且 $I$ 上 $x$ 介于两个正的常数倍 $m^{-2}$ 之间。弧外用等比求和及 $|\sin(v/2)|\ge |v|/\pi$（$|v|\le\pi$），得 $R\le4^{-p}$。弧内 $|t-t_0|\le1/(mp)$ 时，平均值实部至少 $1-1/(2p^2)$，故 $R$ 有与 $n$ 无关的正下界。由此

$$
\int R x\ \gtrsim\ (m^3p)^{-1},\qquad
\frac{\int_{I^c}R}{\int R x}=O(4^{-p}m^3p),\qquad
\frac{\int_I R}{\int R x}=O(m^2).
$$

第一个符号意为左侧大于某个固定正常数乘以右侧。设 $A=\int R x$、$J=(0,\pi/2)$。即使弧外的校正项为负，仍有

$$
A-\int_J R\left(x(1-x)-\frac{3}{4n}\right)
\le \int_I R x^2+\frac{3}{4n}\int_I R+
\left(1+\frac{3}{4n}\right)\int_{I^c}R.
$$

这是因为 $I\subset J$ 且 $0\le x\le1$。除以 $A$ 并代入式 (13)，得

$$
\frac1n\ \ge\ \lambda_{d+k+1}
\left[1-O(m^{-2}+m^2/n+4^{-p}m^3p)\right].
$$

由式 (1) 已知最小 $d$ 与 $\sqrt n$ 同阶，故
$\lambda_{d+k+1}=\pi^2(d+k+3)^{-2}(1+O(1/n))$。整理得到

$$
\pi\sqrt n-O\big(n^{1/6}(\log n)^{2/3}\big)
\ \le\ D(n+1)\ \le\ \pi\sqrt n+O(n^{-1/2}).
$$

这里的上界直接来自式 (1) 和 $\arctan$ 在零点的展开。未证明余项的阶最优。
