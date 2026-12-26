# 两条缺边的联合影响及其一阶导数

[主定理](TIE.md) · [换测度](TRANSFER.md) · [常数复算](check.py)

沿用 $n\ge10^{24},\ 1.1\le c\le10,\ y=\log n,\ z=c/n,\ \theta=\log c$。令
$$
 t=-\log p=\frac{\log(n/c)}{2n-4},\quad
 \lambda=nt,\quad x=1/\lambda,\quad h=e^t-1.
$$
使用范数 $\|f\|_1=|f|+|\partial_\theta f|$，乘积的范数至多为范数乘积。$0.479y\le \lambda\le0.51y$，$T=\|t\|_1\le0.52y/n$，$\|h\|_1\le0.53y/n$，$\|h-t\|_1\le T^2$。

固定一张图 $H$，$m=|E(H)|$，$d_i$ 为度，$\mu=2m/n$，$V=n^{-1}\sum_i(d_i-\mu)^2$。本篇用 $b$ 作为最大度的上界，$9y\le b\le1800y$。$K=K_n$，$F=K-H$，$J(H)=\sum_i\binom{d_i}2$。记 $\Pr_G(H)$ 为宿主 $G$ 恰好得到 $H$ 的概率，$Z(G)$ 为其空图概率。对两条标记边 $\alpha,\beta$，$\mathcal D$ 表示按相邻和分离两类分别均匀抽取后取平均之差，顺序为 $B-A$。

本篇的主要估计是，在 $m\le8n$ 时，
$$
 L(H)=t^{-2}\mathcal D\!\left[\Pr_{K-\{\alpha,\beta\}}(H)/\Pr_K(H)\right],\qquad
 \left\|L(H)-[(1-x)^2(V-c)-x^2(\mu-c)]\right\|_1
 \le 1500 b^2 y/n. \tag{1}
$$
这里求导固定 $H$ 和两类标记的抽样规则。关键是连空图概率之比也能在同一精度下求导。

## 1　把空图概率及其导数一起控制

$F$ 的最小度至少为 $n-1-b>1$，全部冲击触发即可得到空图，故 $Z(F)>0$。对 $I\subseteq F$ 记 $r_I=Z(F-I)/Z(F)$。对 $e=ij\in F$，记 $z_e=ze^{t(d_i+d_j)}$，这是 $F$ 上单边存活率。完全图上指定一组边全活的冲击指数，等于各边触及的冲击数之和减去内部相邻边对数。因此
$$
 \Pr_K(H)=z^m e^{tJ(H)} Z(F),\qquad
 Z(F)=\sum_{U\subseteq F}(-1)^{|U|}\prod_{e\in U} z_e\, e^{tJ(U)} .
$$
去掉 $Q\subseteq F$ 等价于把每个 $z_e$ 乘 $1+\delta_e$，其中 $e\in Q$ 时 $\delta_e=-1$，其余为 $e^{t\ell_e}-1$，$\ell_e$ 是与 $e$ 相邻的标记数。把乘积展开，对被标记的必选边集 $I$ 先条件于全部存活，可得[删边恒等式](../CONNECTIVITY.md)
$$
 r_Q=\sum_{I\subseteq F}(-1)^{|I|}e^{tJ(I)}r_I\prod_{e\in I}\delta_e z_e . \tag{2}
$$

**一个有限的导数估计。** 当 $|Q|\le34$ 时，
$$
 \|r_Q-1\|_1\le800y/n . \tag{3}
$$
首先 $z_e\le11/n$，$\|z_e\|_1\le21/n$，$\|z_e-z\|_1\le22 b y/n^2$。用 $\|e^{t\ell}-1\|_1\le0.53\ell y/n$（$0\le\ell\le34$），按相邻标记数求和，
$$
 W_Q=\sum_{e\in F}\|\delta_e z_e\|_1
 \le 21|Q|(1+1.06y)/n\le780y/n .
$$
当 $|Q|\le2$ 有 $W_Q\le50y/n$，只有一个时有 $W_Q\le25y/n$。

对任意 $I$，Harris 不等式和删边耦合给出 $0\le r_I\le (1-11/n)^{-|I|}$，见[前作](../pivot/SWAP.md)第 2 节。任意宿主上正概率事件的对数导数绝对值至多 $n^3$。事实上每个冲击配置的对数导数绝对值至多 $\binom{n-1}2n/[(2n-4)(1-p)]$，且 $1-p>1/n$。恒为零的事件直接略去。又 $J(I)\le(n-2)|I|$，所以 $e^{tJ(I)}\le n^{|I|/2}$。由此 (2) 的 $|I|\ge35$ 部分范数至多
$$
 n^6\sum_{j\ge35}\frac{(1000y/\sqrt n)^j}{j!}<n^{-4}. \tag{4}
$$
这里允许粗估导数，只用在高阶尾项。具体地，$\|\delta_e z_e\|_1$ 的各阶基本对称和不超过 $W_Q^j/j!$，而 $\|e^{tJ(I)}r_I\|_1$ 至多是 $n^6$ 乘 $n^{j/2}(1-11/n)^{-j}$，因为两个空图概率的对数导数之差至多 $2n^3$。对 $|I|\le34$，$\|e^{tJ(I)}\|_1\le1.001$。设 $M=\max_{|I|\le34}\|r_I-1\|_1$，取 (2) 非常数项得到
$$
 M\le1.001(e^{780y/n}-1)(1+M)+n^{-4}.
$$
解一次线性不等式即得 (3)。这一步无需对渐近余项形式求导。

## 2　单边项、重复命中与其余项

记 $s_e=z_e r_{\{e\}}$，$N_F(e)$ 为相邻的其他余边，定义
$$
 L_e=s_e-h\sum_{f\in N_F(e)}s_f,\qquad L_0=z(1-2\lambda).
$$
若 $e\notin F$，直接定义 $L_e=L_0$。由 (3) 有 $\|s_e-z\|_1\le60 b y/n^2$，且 $|N_F(e)|$ 与 $2n$ 相差至多 $2b+4$。故
$$
 \|L_e-L_0\|_1\le70 b y^2/n^2,\qquad
 \|r_{\{e\}}-1-L_0\|_1\le80 b y^2/n^2\quad(e\in F). \tag{5}
$$
第一项把 $s_f$ 代为 $z$ 再把 $h$ 代为 $t$ 即得，第二项用 (2) 中二阶以上的和不超过 $2(25y/n)^2+n^{-4}$。

现在令 $Q=\{\alpha,\beta\}\subseteq F$，$I_B$ 为两标记相邻的指示。将 (2) 的一阶项准确拆为
$$
 L_\alpha+L_\beta +h I_B(s_\alpha+s_\beta)
 -h^2\sum_{f\in N_F(\alpha)\cap N_F(\beta)}s_f .
$$
最后两项分别来自一条标记影响另一条、两条标记同时影响同一条余边。相邻时共同邻边数在 $[n-2-b,n-2]$ 内，分离时至多 4。于是这两项之和与 $I_B U$ 的差的范数至多 $200 b y^3/n^3$，其中 $U=z(2t-nt^2)$。具体地，把 $s$ 代为 $z$ 的误差至多 $(2\|h\|_1+n\|h\|_1^2)60 b y/n^2$，计数误差至多 $(b+4)\|h\|_1^2\|z\|_1$，最后用 $\|h-t\|_1\le T^2$。

在二阶项中先把 $e^{tJ(I)}r_I$ 换成 1，误差范数至多 $1000(y/n)W_Q^2$。剩下的是
$$
 \frac12\left[\left(\sum_e\delta_e z_e\right)^2-\sum_e(\delta_e z_e)^2\right].
$$
第一和与 $-2L_0$ 的差范数至多 $150 b y^2/n^2$。可用前述一阶计算，把 $s_e$ 换成 $z_e$，误差界仍成立。第二和与 $2z^2$ 的差范数至多 $5000 b y^2/n^3$，其中两条标记用 $\|z_e-z\|_1$，其余至多 $4n$ 条用 $\|\delta_e z_e\|_1\le24 y/n^2$。三阶以上的总范数至多 $2W_Q^3+n^{-4}$。合计有
$$
 r_Q=C_0+(L_\alpha-L_0)+(L_\beta-L_0)+I_B U+E_Q,\qquad
 C_0=1+2L_0+2L_0^2-z^2,\quad \|E_Q\|_1\le 2\cdot10^4 b y^3/n^3. \tag{6}
$$

## 3　缺边位置平均

对所有无向点对令 $w_{ij}=e^{t(d_i+d_j)}\mathbf1_{\{ij\in F\}}$，$S_i=\sum_{j\ne i}w_{ij}$。标记与 $H$ 相交时取比值为零，其余情形
$$
 \Pr_{K-Q}(H)/\Pr_K(H)=w_\alpha w_\beta r_Q .
$$
对向量记 $\mathcal V(v)=\sum(v_i-\bar v)^2$。前作的[行和恒等式](../uniform/LEFT.md)式 (2) 给出
$$
 C_n\mathcal D[w_\alpha w_\beta]=
 \frac{n+1}{n^2}\mathcal V(S)-\frac{2(n-1)}{n^2}\mathcal V(w),\qquad
 C_n=\frac{(n-1)(n-2)(n-3)}n .
$$
对行和作一次展开，
$$
 S_i=n-1+tn\mu+(\lambda-1)d_i+E_i,\qquad
 \|E_i\|_1\le2T(b^2+b)+4nT^2b^2\le2 b^2 y^2/n .
$$
前一部分扣除对角线和 $H$ 的边，后一部分是指数余项。利用 $\sum_i|d_i-\mu|\le32n$，将行和平方展开，
$$
 \|\mathcal V(S)-n(\lambda-1)^2 V\|_1\le70 b^2 y^3,\qquad
 \|\mathcal V(w)-m\|_1\le2 b^2 y^2 .
$$
第二式先以 1 为中心，$H$ 上恰给出 $m$。再扣去 $\binom n2(\bar w-1)^2$。用 $1-6/n\le C_n/n^2\le1$，得到
$$
 \|n^2\mathcal D[w_\alpha w_\beta]-[(\lambda-1)^2V-\mu]\|_1\le100 b^2 y^3/n . \tag{7}
$$

最后乘回 (6)。两种标记类型下每条单独标记都均匀，所以可加的两项单独作差为零。每类中有
$$
 \mathbb E\|w_\alpha w_\beta-1\|_1\le 40y/n .
$$
事实上，至少一条标记在 $H$ 内的概率至多 $32/(n-1)$，而不管两标记是否相邻，四个端点（按重数）的度数和期望为 $4\mu\le64$。指数余量的范数用 $0.53y/n$ 乘度数和。因此两项乘回边权后，作差的误差至多 $11200 b y^3/n^3$。又 $\|C_0-1\|_1\le45 y/n$。直接由定义 $\|U\|_1\le6y^2/n^2$。结合 (7) 及 $\|w_\alpha w_\beta\|_1\le1.01$，有
$$
 \left\|n^2\mathcal D[w_\alpha w_\beta r_Q]
 -[(\lambda-1)^2 V-\mu+(2\lambda-\lambda^2)c]\right\|_1
 \le 300 b^2 y^3/n .
$$
具体地，以 $b^2y^3/n$ 为单位，(7) 用去 100，乘上 $C_0-1$ 的项至多用去 45（由 (7) 得 $\|n^2\mathcal D[w_\alpha w_\beta]\|_1\le b^2y^2$），可加项、$U$ 和 $E_Q$ 各项合计至多用去 $(11200+240+40400)/b$。在标记与 $H$ 相交时，(6) 可任意延拓，因为乘数为零。最后乘以 $1/\lambda^2$，其范数至多 $5/y^2$，即得 (1)。
