# 二阶 SSPRK 步内输出的最低次数

**结论。** 固定最优显式二阶 SSPRK$(s,2)$，原级点、原步末值、SSP 系数 $s-1$ 全部保留，只复用当前步的各级导数。连续二阶输出所需的最低全局多项式次数 $D(s)$ 非降，且

$$
\lim_{s\to\infty}\frac{D(s)}{\sqrt{s-1}}=\pi.
$$

所有 $s\ge2$ 都有构造。已精确确定 $2\le s\le104$ 的每个取值，并给出任意 $s$ 的有限半正定充要判据。尚无逐级闭式公式。稿件经过项目内复核，尚未经过外部同行评议。

[问题来历与研究综述](README.md) · [英文论文](paper/minimum-degree.pdf) · [LaTeX 源码](paper/minimum-degree.tex) · [复算附录](paper/SUPPLEMENT.md) · [反驳性复核](review/REPORT.md) · [谱构造先例](review/PRIORITY.md)

[一般定理与证明](PROOF.md) · [有限判定与证书原理](FINITE.md) · [优先权检索](SOURCES.md) · [研究计划](PLAN.md)

## 一般定理如何使用

记 $n=s-1$。主证明第 3 节给出全级数显式构造，第 4、5 节给出下界。取 $N=\lceil\pi/\arctan(n^{-1/2})\rceil$，则

$$
\frac{\pi}{2\arctan(n^{-1/2})}-1\le D(s)\le\min\{s,N-1\},\qquad
D(s)=\pi\sqrt n+O\big(n^{1/6}(\log n)^{2/3}\big).
$$

上界用路径矩阵的特征向量产生低次概率多项式，在原有整数级点之间分配质量。关键是对两个移位逆矩阵作估计，证明舍入后仍有 $b_1(x)\le1/n$。下界利用全体权重差的精确方差，在靠近左端的短区间应用 Fejér 不等式。只看第一项虽能得到有限下界，却损失渐近常数。

## 每个区间的次数都已确定

| 级数 $s$ | $D(s)$ | 级数 $s$ | $D(s)$ | 级数 $s$ | $D(s)$ |
|---|---:|---|---:|---|---:|
| 2–4 | 2 | 23–26 | 10 | 61–65 | 18 |
| 5 | 3 | 27–30 | 11 | 66–72 | 19 |
| 6–7 | 4 | 31–34 | 12 | 73–78 | 20 |
| 8–10 | 5 | 35–39 | 13 | 79–84 | 21 |
| 11–12 | 6 | 40–44 | 14 | 85–91 | 22 |
| 13–15 | 7 | 45–49 | 15 | 92–97 | 23 |
| 16–19 | 8 | 50–54 | 16 | 98–104 | 24 |
| 20–22 | 9 | 55–60 | 17 | | |

例如 $s=100$，$23$ 次最多支持 $97$ 级，$24$ 次最多支持 $104$ 级。故 $D(100)=24$。若直接四舍五入 $\pi\sqrt{99}$ 会得到 31。另已证明 $s\ge105$ 时至少 25 次，未确定 $D(105)$ 的等号。

## 复核与试用

在仓库根目录运行。验证和求值仅用 Python 3.10 以上的标准库。也可把本目录单独复制出来，去掉命令中的目录前缀。

~~~sh
python -I -B research_notes/experiments/raederhans/ssp-dense-degree/verify.py
python -I -B research_notes/experiments/raederhans/ssp-dense-degree/check_examples.py
python -I -B research_notes/experiments/raederhans/ssp-dense-degree/weights.py 5 1/2
python -I -B research_notes/experiments/raederhans/ssp-dense-degree/weights.py 100 1/2
python -I -B research_notes/experiments/raederhans/ssp-dense-degree/weights.py 128 1/2 --spectral
~~~

- [verify.py](verify.py) 读取 [certificates.json](certificates.json) 的 22 对证书。各对分别证明最大可行规模和再加一级时的不可能性。全区间用有理数 Bernstein 二分，最深 16 层。不可行性用有限非负线性组合与严格有理数余量核对。程序不调用优化器。二次分类另有手算证明。
- [weights.py](weights.py) 在表内给定有理 $x$ 时返回最低次数方案的精确权重。输出每行是级编号和权重。五级半步给出 $(7/30,13/120,13/120,1/40,1/40)$。对任意级数可选 --spectral 使用一般构造进行浮点求值。谱构造只保证 $N-1$ 的次数上界。式 (1) 中的 $s$ 次上界另由二项尾分布给出。有限级数时，两者都可能超过最低次数。实际求值为 $u_{\mathrm{old}}+h\sum b_i(x)f_i$。
- [check_examples.py](check_examples.py) 对表内全部级数在 5 个有理点共作 515 次精确检查。一般构造在表内和 128、256、1000、4096 级的 33 个点共作 3531 次浮点检查，容差为 $10^{-10}$。检查两条阶条件、权重次序、上限和端点。4 个故意损坏的样例均被拒绝。这些点检只核对实现。
- [search.py](search.py) 是可选的探索工具。需要 NumPy 与 SciPy。从空的临时目录调用脚本并提供 n,d 形式的参数，例如 9,5 和 10,5。浮点线性规划在 Chebyshev 点上最大化公共余量，再对候选多项式的负极小值补点。生成的文件仅为候选，必须通过验证器的 upper 或 lower。早期证书来自不同密度的固定网格，复核无需重现求解器选取的基。

## 基线、查重和局限

- 本题为应用数学方向的理论研究和探索性计算。分支 `applied/raederhans/ssp-dense-degree`，基线 `5b84eb771183c176c5479392019ec29b0bc8ecdd`，研究计划提交 `0f24ca034ec20cc65c6499d47aced961df931309`。未申领上游编号，无关联 Issue。
- builds_on 为 [Ketcheson 等的定理 6 与备注 1](https://arxiv.org/html/1605.02429v2#S4.SS5)。原论文已完成二次分类。本轮把更高次数的存在性进一步写成最低次数问题。近期预印本、代码和正算子文献的具体分界见[检索记录](SOURCES.md)。未见同题结果不构成首发证明。
- Windows 环境，Python 3.12.10、NumPy 2.4.6、SciPy 1.17.1。搜索与验证分开实现，定理另做逐式交叉检查。无随机数据、外部答卷或训练集。未进行 PDE 求解速度、实际大步长的舍入误差或高阶方法推广实验。
- 试探时二项尾分布只能给出线性次数。一般正算子路线的常数过宽。仅做固定网格检验时，八次等多个候选在格点之间出现负值，已拒绝并重新搜索。证据只保留通过全区间复核的版本。
- 本目录沿用项目的研究笔记位置。共享提交检查只接受已编号的 01–14 实验目录，本题尚不在该列表内。未改动共享检查器、历史实验或首页。建议外部复核者优先查中文笔记的式 (8)、(10)、(13)、(16)，对应英文论文式 (3.4)、(3.7)、(4.3)、(5.6)，并查找逼近论中表述不同的等价结果。
