# 整个剩余区间内，连通图的平均度集中在哪里

[导读](README.md) · [广度优先搜索计数](BFS.md) · [常数复算](breadth.py)

**定理。** 在完整宿主 $K_n$ 的原冲击模型中，令 $H$ 为幸存图，$\mu=2|E(H)|/n$。对 $n\ge10^7,\ 1.1\le c=np^{2n-4}\le10$，定义
$$
 m(c)=c+\frac{2c}{e^c-1}.
$$
对 $0<\epsilon\le1$，
$$
 \Pr_K\!\left(|\mu-m(c)|\ge\epsilon\ \middle|\ H\text{ 连通}\right)
 \le 2\exp\!\left(1000\log n-\frac{n\epsilon^2}{45}\right)+e^{-0.13n}. \tag{1}
$$
例如 $n\ge10^8$ 时，平均度偏离 $m(c)$ 达 $0.1$ 的条件概率小于 $e^{-3700}$。式 (1) 对极小的 $\epsilon$ 可能超过 1。它给出整个区间上的显式误差，适用于缺边位置平均之前的完整宿主。平均度集中本身不能判断交点的斜率。

## 1　权重和的上下界

记 $y=\log n$，$t=-\log p$，$D=\lfloor1/(2t)\rfloor$，$\mathcal C$ 表示连通，$\mathcal H$ 表示最大度不超过 $D$。本篇不限制平均度。沿用[搜索计数](BFS.md)中的 $W(a),g(a),P_a$。现在取 $1\le a\le11$。
$$
 |\log W(a)-ng(a)|\le110,\qquad
 \sum_{\mathcal C\cap\mathcal H,\ |E(H)|\le8n}(a/n)^{|E(H)|}\ge W(a)/(2n).
 \tag{2}
$$
确实，$a-73/n\le(n-1)\log(1+a/n)\le a$，故 $P_a\ge1-e^{-0.99a}$。第一式仍由 $\log(1-e^{-u})$ 的斜率界得到。第二式沿用搜索队列的循环平移下界，发现次数和辅助图单点度的均值至多 $a/(1-e^{-0.99a})<12$。取 $k=\lceil10y\rceil$，任一计数达到 $k$ 的总概率至多 $2n(12e/k)^k\le2n^{-9}$。辅助图边数达到 $7n$ 的概率用 $1.2$ 的边数次幂估计，至多 $e^{1.1n}1.2^{-7n}<e^{-0.15n}$。两者之和小于 $1/(2n)$。

即使没有平均度限制，删去 $H$ 的边的每一步仍有单边存活率至多 $1.65^2(c/n)$。每条边最多有 $2n$ 条邻边。[空图比值证明](SWAP.md)式 (3)、(4) 给出，若 $H\in\mathcal H$ 且有 $m$ 条边，
$$
 e^{-56tm}\le(1-55t)^m\le Z(K-H)/Z(K)\le (1-28/n)^{-m}\le e^{5tm}.
 \tag{3}
$$
这里 $6.9<nt\le0.522y$，$t<0.000000841$。单步损失上界用 $2nh(c/n)1.65^2 G^4/(1-28/n)^2<55t$，$G=e^t,\ h=G-1$。

将 (2)、(3) 用于原模型的连通概率，$J(H)\ge0$，得到
$$
 R_K\ge Z(K)W(c)e^{-448tn}/(2n)\ge e^{-0.42n}. \tag{4}
$$
末步用 Harris 下界 $Z(K)\ge (1-c/n)^{\binom n2}\ge e^{-cn/2-55}$ 和 $\log(1-e^{-1.1})>-0.41$。

## 2　最大度例外和指数权重

若有点度达到 $k=D+1$，必有一颗 $k$ 边星全活。故
$$
 \Pr_K(\mathcal H^c)\le n\left(\frac{ec}{k}e^{t(k-1)/2}\right)^k\le ne^{-0.56n}.
$$
用 $k\ge0.94n/y$ 和 $t(k-1)/2\le1/4$，括号的对数至多 $1+\log10+\log(y/0.94)-y+1/4\le-0.56y/0.94$。与 (4) 相除给出 (1) 最后一项。

对其余图，搜索计数的指数上界变为
$$
 \sum_{\mathcal C\cap\mathcal H}(a/n)^m e^{tJ(H)+5tm}\le W(a)e^{980tn}. \tag{5}
$$
仍用发现次数和辅助图向前、向后两部分的度，均截断在 $D$。把 $5tm$ 写成 $2.5t\sum_i d_i$。与[原矩估计](BFS.md)第 2 节同理，每点指数除以 $t$ 后至多为 $2.5$ 加三个 $\phi$ 值之和，$\phi(i)=(3i^2+6i)/2$。若 $U$ 为均值至多 12 的二项变量，$j=1,2$，则
$$
 \mathbb E e^{jt\phi(U\wedge D)}-1
 \le 1.2jt(1.5\cdot12^2+4.5\cdot12)
 +jt\sum_{i\ge221}\phi(i)[12 e^{j(0.75+3t)}]^i/i! .
$$
前 220 项用指数因子不超过 $1.2$，尾和相邻比小于 $1/4$。右侧分别小于 $325t,649t$。对发现次数用乘积期望上界，对另外两组用 Cauchy–Schwarz 不等式。由 $325+649+2.5<980$ 得 (5)。

## 3　对数参数的两侧比较

取 $\theta=\pm\epsilon/12$，$a=ce^\theta\in[1,11]$。当 $\theta>0$ 取上尾，当 $\theta<0$ 取下尾，记所取事件为 $E_\theta$。在该事件上有
$$
 (c/a)^m\le\exp[-n(\theta m(c)+|\theta|\epsilon)/2].
$$
由 (3) 至 (5)，$\Pr_K(E_\theta\cap\mathcal H\mid\mathcal C)$ 的对数至多
$$
 1428tn+\log(2n)+220+
 n[g(ce^\theta)-g(c)-\theta m(c)/2-|\theta|\epsilon/2].
$$
前三项小于 $1000\log n$。$g(ce^\theta)$ 对 $\theta$ 的导数为 $m(a)/2$，二阶导数为 $a/2+a\,\frac{d}{da}[a/(e^a-1)]\le11/2$。故方括号至多 $11\theta^2/4-|\theta|\epsilon/2\le-\epsilon^2/45$。两侧相加再补回最大度例外，得到 (1)。

**与待证问题的联系。** 令 $u=c/(e^c-1)$，此前[临界窗口估计](../CONNECTIVITY.md)的极限差为 $u(2-c-u)=u[4-c-m(c)]/2$。所以预测的极限交点满足 $c+m(c)=4$。式 (1) 直接控制这里出现的平均度。若要由此证明有限图的唯一性，还需把条件度方差和等优点的导数也纳入误差估计。
