# 谱构造究竟有多少是已有方法

**判断。** 谱概率逐项可由历史公式得到，仿射均值和整数化也有直接先例。把整套谱构造笼统列为首创会过度主张。可据实陈述本文证明了特定谱概率的移位倒数矩界、取整后保留完整 SSP 系数，以及固定二阶方法族的最低次数极限与有限门槛。未检出证明全部这些结论的同题文献，不能凭此保证首发。

2026 年 12 月 26 日检索。对照版本为 0855072941a7d54074db29fb80d13d92044d45b9 的式 (7)–(13)。[前一轮同题记录](../SOURCES.md)包含期刊版、勘误和代码来源。本轮把相同数学对象的判别放在关键词命中之前。

## 逐项相同的谱概率

令 $\alpha=\pi/N$，$v_j(k)=\sqrt{2/N}\sin(jk\alpha)$，$1\le j,k<N$。原谱权重为

$$
r_j(t)=\left|\sum_{k=1}^{N-1}v_j(k)v_1(k)e^{ikt}\right|^2.
$$

1. **正弦窗周期图。** Riedel 与 Sidorenko 的单窗周期图式 (4)，取长度 $N-1$、数据 $v_1$、窗 $v_j$、频率 $-t/(2\pi)$，逐项即为 $r_j$。正弦窗定义在引理 3.4 前。这一等价性不需要取极限。信号处理里的合并谱估计常对多个分量加权平均。本文使用整列分量构造概率分布。[1995 期刊论文](https://doi.org/10.1109/78.365298) · [公开全文第 4、7 页](https://arxiv.org/pdf/1803.04078#page=4)
2. **正弦谱法。** Bao 与 Jaksch 的式 (2.13)–(2.14) 对逐点乘相位后的数据做离散正弦变换。取第一正弦模输入和线性势的相位，按正交归一化，得到同一复振幅。这里只比较该子步，未将演化的其余因子当成本题的一部分。[原文 §2.1](https://arxiv.org/html/math/0303158#S2.SS1) · [期刊版](https://doi.org/10.1137/S0036142902413391)
3. **连续余弦谱与求积。** Appl 与 Schiller 的表 2、式 (24)、(40)、(68)–(72) 给出正交多项式余弦算子的矩和谱表示。选择第二类 Chebyshev 多项式 $U_\ell$ 与状态 $\phi_k=v_1(k)e^{ikt}$，记 $K(y)=|\sum_k\phi_k U_{k-1}(y)|^2$。对归一化测度 $(2/\pi)\sqrt{1-y^2}\,dy$，取 $N-1$ 点 Gauss–Chebyshev 求积，则 $y_j=\cos(j\alpha)$、$\omega_j=(2/N)\sin^2(j\alpha)$，且 $\omega_j K(y_j)=r_j(t)$。求积精确到 $2N-3$ 次，覆盖 $K$ 和 $yK$。三项递推即给出 $\sum y_jr_j=\cos\alpha\cos t$，换元后得到 $\mathbb EW=nx$。这是将两份既有公式组合后的推导。原文处理连续谱。[Appl 与 Schiller，2005](https://arxiv.org/html/quant-ph/0503147) · [NIST DLMF 式 3.5.24](https://dlmf.nist.gov/3.5.E24)

## 共享部分技术但目标有别

- **相位估计。** Berry 与 Wiseman 式 (10) 重新编号即为同一初始正弦向量，式 (3)–(5) 采用不同的测量。相同初始向量并不决定概率分布。[论文](https://arxiv.org/pdf/quant-ph/0009117#page=2)
- **正多项式核。** Kirschner 与 de Klerk 第 2 节的式 (9)、(11)–(12) 可核对经典三角多项式极值及正弦向量。写 $A(u)=\sum v_1(k)e^{iku}$，这里的 $r_j=|A(t+j\alpha)-A(t-j\alpha)|^2/(2N)$ 带相干交叉项，直接平移平均 $|A|^2$ 给出不同的核。Raikov 与 Beltukov 对 Jacobi 核的分辨率采用阻尼矩指标，见式 (31)、(42)、(51)–(52)。[SIAM 论文](https://doi.org/10.1137/22M1494476) · [Jacobi 核](https://arxiv.org/html/2407.03328v1)
- **等距节点。** Gavrea、Gonska 与 Kacsó 在 1996 年定理 5 的证明中，先对等距节点作分段线性插值再施加保持一次函数的正算子。帽函数值正是相邻整数的无偏舍入概率。已有算子及目标误差与本文不同。随机舍入文献也有同一标量规则。[原文第 29–30 页](https://doi.org/10.1016/0898-1221(96)00163-0) · [随机舍入式 (2.1)–(2.2)](https://doi.org/10.1098/rsos.211631)
- **SSP 与矩。** Yu、Zhu 与 Weng 以相位型分布处理基础方法的阶条件和稳定系数。概率解释不是本题独有。原二阶密集输出问题的直接出处仍是 Ketcheson 等的定理 6 与备注 1。[2026 年预印本](https://arxiv.org/abs/2610.37425) · [原文](https://arxiv.org/html/1605.02429v2#S4.SS5) · [勘误](https://www.davidketcheson.info/papers/2017_dense/)

## 仍需本文证明的部分

这些对应关系还没有给出固定整数格上的 $nx\,\mathbb E[1/(1+Z)]\le1$。精确均值本身不足以保证这一点。取 $n=5,N=4,x=1/2$ 得均值正确的反例，见[审稿记录](REPORT.md)。正文需具体证明两移位逆矩阵界、取整后的严格余量及对任意可行多项式族成立的局部方差下界。

检索渠道包括公开论文索引、预印本全文、出版商页面、作者手稿和 GitHub 代码。关键词组涵盖 SSPRK continuous extension、optimal degree dense output、sinusoidal tapers periodogram、sine state canonical phase、positive operators equidistant nodes、Chebyshev second kind quadrature、tridiagonal resolvent shifted phase、inverse moment 与 stochastic rounding。GitHub 复查了 [NodePy](https://github.com/ketch/nodepy/blob/d5d4ebd7ff0a419e13e09ff039f3296c1d9c8484/nodepy/runge_kutta_method.py#L3562-L3604) 和 [Trixi 的时间积分说明](https://github.com/trixi-framework/Trixi.jl/blob/HEAD/docs/src/time_integration.md)。泛词检索存在大量书目和通用求解器命中。未索引、尚未公开、表述不同或无法取得的工作仍可能改变优先权判断。
