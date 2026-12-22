# 两次限制范围，比较连通条件下的协方差

[主定理](TIE.md) · [起点矩](ROOT.md) · [局部展开](LOCAL.md) · [常数复算](check.py)

沿用 $n\ge10^{24},\ 1.1\le c\le10,\ y=\log n,\ z=c/n,\ \theta=\log c,\ t=-\log p$。$\mathbb P_0$ 是独立开边率 $z$ 的图，$\Pr_K$ 是完整宿主的原冲击模型。以 $\mathbb E_0,\mathbb E_*$ 分别记给定连通 $C$ 后的期望。设 $H$ 有 $m$ 条边，最大度 $\Delta$。用到的统计量为
$$
 \mu=2m/n,\quad j=J(H)/n,\quad V=2j+\mu-\mu^2,\qquad
 \mu_0=\mathbb E_0\mu,\quad j_0=\mathbb E_0 j .
$$
由[起点矩](ROOT.md)及置换对称性，$\mu_0<12,\ j_0<100$。以下 $\sigma_0$ 表示独立边模型给定连通后的标准差。

## 1　从搜索记录控制波动

先用粗组覆盖 $1.1\le c\le10$。只在 $1.5\le c\le1.7$ 时再定义细组。设 $\mathcal T=\mathcal T(L,b,q,A_1,A_2)$ 为满足下列条件的图，
$$
 \Delta\le b,\quad m\le8n,\quad
 |\mu-\mu_0|\le A_1\sqrt{q/n},\quad
 |j-j_0|\le A_2 L\sqrt{q/n}.
$$
$\mathcal T_c$ 的五个参数为 $(600y,1800y,2500y,50,100)$，$\mathcal T_f$ 用 $(4y,9y,13y,10,12)$，后者包含于前者。要证
$$
 \begin{aligned}
 \mathbb P_0(\mathcal T_c^c\mid C)&\le n^{-2498},&
 \sqrt n\big(\sigma_0(\mu),\sigma_0(j),\sigma_0(V)\big)&\le (80,100L,300L),\\
 \mathbb P_0(\mathcal T_f^c\mid C)&\le n^{-12},&
 \sqrt n\big(\sigma_0(\mu),\sigma_0(j),\sigma_0(V)\big)&\le (5,6L,13L).
 \end{aligned}\tag{1}
$$
两行分别使用各自的 $L$，第二行还有 $\sigma_0(m)\le2.2\sqrt n$。

**搜索记录。** 给定全部发现时间不超过 $N=n-1$，沿用[起点矩](ROOT.md)的 $X_i,N_i,P$，设 $X_n=0$。$s_i$ 为第 $i$ 个出队点的发现时间，$s_1=0$，其余为排序后的时间。写 $u_i=(N_{i-1}-s_i)_+$。搜索成功时，这正是第 $i$ 个点的未试关联边数。对非起点，发现后至出队前有 $i-s_i-1$ 个已处理的非父点，出队时后面已发现的点有 $1+N_{i-1}-i$ 个，合计为 $u_i$。起点无未试边。所有未试边最后独立填入。

在所有发现记录上定义
$$
 l_i=\mathbf1_{\{i>1\}}+\min(X_i,L)+zu_i,\quad
 A=\tfrac12\sum_i l_i,\qquad B=\tfrac12\sum_i[l_i(l_i-1)+z(1-z)u_i].
$$
在 $P$ 上且所有 $X_i\le L$ 时，$A,B$ 恰为给定记录后 $m,J$ 的条件均值。一次更换发现时间使 $X$ 的绝对变化和至多 2。所有累计数、所有顺序统计量的绝对变化和分别至多 $n$，故 $\sum|\Delta u_i|\le2n$，$\sum|\Delta l_i|\le2+2c$。因此 $A,B$ 的单变量振幅分别至多 $11,25L$，在细组参数范围内至多 $2.7,5.5L$，后一项用 $5.4(L+2.7)+1.7\le5.5L$。若振幅为 $h$，由独立有界差分不等式，偏离未施加 $P$ 时的均值超过 $h\sqrt{nq}$ 的概率至多 $2e^{-2q}$，方差至多 $nh^2/4$。这些结论也可由依次揭示独立时间、对每个鞅差使用区间长度界得到。再条件于 $P$ 时，概率与对原中心的二次矩在粗、细两行分别至多乘 20 和 2，见[起点矩](ROOT.md)第 4 节。

**填入未试边。** 截断度数，令 $J_s=\sum_i\binom{\min(d_i,\lfloor b\rfloor)}2$。给定成功记录，揭示一条未试边的条件期望鞅差，对 $m$ 至多 1，对 $J_s$ 至多 $2b$。对应条件方差至多 $z$ 与 $4b^2z$，因为鞅差等于一个中心化伯努利变量乘以两个取值的条件期望差。总条件方差分别至多 $cn/2,2cnb^2$。所以偏离各自条件均值超过 $5\sqrt{nq},25L\sqrt{nq}$ 的概率分别不超过 $2e^{-q}$。在细组参数下，阈值可分别改为 $2\sqrt{nq},6L\sqrt{nq}$。这里用有界鞅差的 Bernstein 界 $2\exp[-r^2/(2(V_0+hr/3))]$，$V_0$ 为条件方差和的上界，$h$ 为增量界。该界由对每步条件指数矩使用 $e^v\le1+v+v^2/[2(1-|v|/3)]$（$|v|<3$）后连乘即得。

**移去截断。** 每个箱数及辅助填边图每点度的均值在两行分别小于 $D_0=12,2.1$，前者用[起点矩](ROOT.md)式 (2) 在第一箱的界。两种计数中任一个大于 $L$ 的概率，各至多 $n(D_0e/L)^L$。对前者条件于 $P$ 再乘 20，后者的界在每个成功记录上成立。粗组这个并集界小于 $n^{-3000}$，细组小于 $n^{-13}$。若两者均未超限，$d_i\le1+2L\le\lfloor b\rfloor$。在首项未超限的记录上，$B$ 与 $J_s$ 的条件均值误差小于 $n^3 n(D_0e/L)^L$。另有 $m>8n$ 的条件概率不超过 $e^{-0.15n}$，见[边数尾界](../pivot/DEGREE.md)第 1 节的指数矩计算，辅助图的期望边数至多 $5n$。

合并二次矩，用填边噪声与记录函数正交，$m,J$ 对记录均值中心的二次矩在粗组下分别至多
$$
 (20\cdot11^2/4+5)n+1,\qquad (20\cdot25^2/4+180)nL^2+1,
$$
细组下分别至多
$$
 (2\cdot2.7^2/4+0.85)n+1,\qquad (2\cdot5.5^2/4+0.85\cdot4.5^2)nL^2+1 .
$$
具体地先算记录函数加截断后的中心化填边噪声。超限时用 $4n^3$ 的绝对界，未超限时用条件均值误差，改回原变量时二次矩的变化小于 1。因此换到真实条件均值时，中心的移动量在两行分别至多 $(30\sqrt n,60L\sqrt n)$ 和 $(2.2\sqrt n,6L\sqrt n)$。例如细组的平均度偏差系数至多 $2(2.7+2+2.2/\sqrt q)<10$，$j$ 的至多 $5.5+6+6/\sqrt q<12$，余量覆盖截断误差。把失败概率相加得到 (1) 的两项概率界。最后一项标准差使用 $V=2j+\mu-\mu^2$，在 $\mu\le16$ 时，$\mu-\mu^2$ 对 $\mu_0-\mu_0^2$ 的差至多 $33|\mu-\mu_0|$，其余仍用边数尾界。

## 2　粗组外的冲击概率

记 $M=\binom n2,\ Z_0=Z(K)/(1-z)^M$，$R_*=\Pr_K(C)$，$D=\lfloor 1/(2t)\rfloor$。对 $Q=\varnothing$ 或指定的两条缺边，以下证明
$$
 \Pr_{K-Q}(C,\mathcal T_c^c)\le n^{-200} R_* . \tag{2}
$$
先排除 $\Delta>D$。由[完整宿主的连通下界](../pivot/DEGREE.md)式 (4) 有 $R_*\ge e^{-0.42n}$。取 $r=D+1$，任一宿主上出现 $r$ 边星的概率至多
$n[(ec/r)e^{t(r-1)/2+4t}]^r\le ne^{-0.55n}$。这是前作第 2 节的星计数，额外 $4t$ 覆盖缺边影响。用 $r\ge0.94n/y$ 即得。

在 $\Delta\le D$ 时，[前作](../pivot/DEGREE.md)式 (3) 给出
$$
 \frac{\Pr_K(H)}{Z_0\mathbb P_0(H)}
 = (1-z)^m e^{tJ(H)}\frac{Z(K-H)}{Z(K)}
 \ \ge\ e^{-58tm}.
$$
又对上述任意 $Q$ 有
$$
 \Pr_{K-Q}(H)\le10 Z_0\mathbb P_0(H)e^{t(J(H)+5m)}.
$$
确实，删去额外标记时存活权至多乘 $e^{4tD}$，空图比值至多再乘 $(1-28/n)^{-2}$。由 (1)，$R_*\ge\tfrac12 Z_0\mathbb P_0(C)e^{-464tn}$。

下文的换测度使用一次 Cauchy–Schwarz 不等式，因此这里需把[搜索计数的指数矩](../pivot/DEGREE.md)加倍使用。仍令 $\phi(i)=(3i^2+6i)/2$，将三个计数在 $D$ 截断。对均值至多 12 的二项变量 $U$，$j=2,4$ 时，
$$
 \mathbb E e^{jt\phi(U\wedge D)}-1
 \le 1.01jt(1.5\cdot12^2+4.5\cdot12)
 +jt\sum_{i\ge1201}\phi(i)[12 e^{j(0.75+3t)}]^i/i! .
$$
前 1200 项用 $e^{jt\phi(1200)}<1.01$，其余用 $t\phi(i)\le(0.75+3t)i$ 直至截断，截断处用至少出现相应次数的并集界。尾和相邻比小于 $1/4$。两个上界分别小于 $600t,1200t$。为说明指数的拆分，令 $v_1,v_2,v_3$ 为发现次数及两方向的辅助度，各截断在 $D$。在 $\Delta\le D$ 时逐点有 $d\le1+\sum v_i$，所以
$$
 \binom d2+\tfrac52d\le\tfrac52+\sum_{i=1}^3\phi(v_i).
$$
放大后右侧可在所有记录上取期望。对发现次数用[多项计数的乘积界](../uniform/TAIL.md)第 3 节，对辅助图按两方向拆开的度用 Cauchy–Schwarz，再计每点常数 $5t$。去掉 $P$ 的代价至多为 20，故
$$
 \mathbb E_0[\mathbf1_{\Delta\le D}\exp(2t[J+5m])]\le20 e^{1810tn}.
$$
于是任意事件 $E$ 满足
$$
 \frac{\Pr_{K-Q}(E,C,\Delta\le D)}{R_*}
 \le100 e^{1369tn}\sqrt{\mathbb P_0(E\mid C)} .
$$
用 $nt\le0.51y$ 和 (1)，并加回高度数星即得 (2)。

## 3　细组内的相对密度

在两组各自的 $\mathcal T$ 内逐条删去 $H$ 的边。每一步调用[局部展开](LOCAL.md)式 (5)，取各组的 $b$。由于 $\log(1-z)=-z+O(z^2)$，每步的 $z$ 项抵消。具体用 $|\log(1+v)-v|\le v^2$（$|v|\le1/2$），得到
$$
 \left|\log\frac{\Pr_K(H)}{Z_0\mathbb P_0(H)}
 -t[J(H)-2cm]\right|\le 10^5 L y^2/n .
$$
因此上式的对数与常数 $tn(j_0-c\mu_0)$ 的距离至多
$$
 \eta_c=60 L y\sqrt{q/n},\qquad \eta_f=7 L y\sqrt{q/n} . \tag{3}
$$
这里用了 $nt\le0.51y$，系数由 $0.51(A_2+c A_1/L)$ 加上余项得到。粗组估计小于 $0.043$，细组小于 $0.0000024$。先用 (2) 及 (1) 把粗组内的密度归一化，得到粗组内 $\Pr_K(H\mid C)/\mathbb P_0(H\mid C)\le2$。故
$$
 \Pr_K(\mathcal T_f^c\mid C)\le3 n^{-12},\qquad
 \Pr_{K-Q}(C,\mathcal T_f^c)\le10 n^{-12}R_* .
$$
第二式还用了在粗组上标记比值至多 2，见[局部展开](LOCAL.md)式 (3) 和第 3 节。在两组分别用 (3) 归一化，得到
$$
 \left|\frac{\Pr_K(H\mid C)}{\mathbb P_0(H\mid C)}-1\right|\le3\eta
 \qquad(H\in C\cap\mathcal T). \tag{4}
$$
确实，两个条件概率在这一组上的总质量差不到 $4n^{-12}$，而组内归一化前的密度最大最小比至多 $e^{2\eta}$。这解释了为何需要先用粗组排除指数倾斜后的尾部。

## 4　对数导数

记 $S_*=\partial_\theta\log\Pr_K(H)$，$S_0=\partial_\theta\log\mathbb P_0(H)=(m-Mz)/(1-z)$，两者都是**未给定连通**的单图对数导数。在细组上
$$
 |S_*-S_0|\le 40 b y,\qquad b=9y. \tag{5}
$$
为免对 (3) 的数值界直接求导，对空图容斥式求导。写 $F=K-H$，$z_e,r_I$ 同[局部展开](LOCAL.md)，$\gamma=1/(2n-4)$。逐项收集一条边或一对相邻边，得
$$
 S_*=m-\gamma J(H)
 -\sum_{e=ij\in F}(1-\gamma(d_i+d_j)) z_e r_{\{e\}}
 -\gamma\!\!\sum_{\{\alpha,\beta\}\subseteq F,\ \alpha\sim\beta}\!\!
 e^t z_\alpha z_\beta r_{\{\alpha,\beta\}}.
$$
单边和与 $Mz$ 的差至多 $60 M b y/n^2+8nz+2\gamma bM(12/n)$。双边和连系数绝对值小于 200，$\gamma J(H)\le101$，$S_0$ 与 $m-Mz$ 的差小于 200。合并即得 (5)。零概率图不需要定义对数导数，涉及它们的尾部估计直接在各自宿主上进行。
