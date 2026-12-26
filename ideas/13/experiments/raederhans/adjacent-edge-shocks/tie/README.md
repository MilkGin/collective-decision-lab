# 两图在右半区打平时，哪一张的导数更大？

[中文稿，16 页](Tie-zh.pdf) · [排版源文件](Tie-zh.tex) · [交点总览](../CROSSINGS.md) · [研究记录](../REPORT.md) · [实验入口](../README.md)

2026-12-22　探索性理论讨论稿，待独立复核。仅讨论每一对相邻边的静默概率同为 $p$ 的原冲击模型。$A$ 从完全图删去两条分开的边，$B$ 删去两条共端点的边。$R$ 是所有顶点仍连通的概率。以下均以 $p$ 增大的方向读图。

## 结论与缺口

**显式门槛。** 对每个 $n\ge10^{24}$，所有 $1/2<p<1$ 上的打平点满足
$$
 1.58<np^{2n-4}<1.60,\qquad
 K_A-K_B=\frac{p(R_A'-R_B')}{R_A}>0.12\frac{(\log n)^2}{n} .
$$
这里 $K_G=pR'_G/R_G$ 是连通条件下关键冲击数的期望。每次打平必然从 B 胜转到 A 胜，右半区恰有一个简单交点。合并[左半区](../FIRST.md)，整个开区间恰好两次反转。这个门槛为证明中各项误差同时足够小的充分条件。第 5 页列出了误差的来源。

**开放范围。** 逐阶证书已覆盖 9 至 18 点。$19\le n<10^{24}$ 仍仅能断言右半区至少一次反转，可能位置见[此前的四档区间](../pivot/README.md)。尚未完成 19 点的整系数计算，也没有找到原模型的第三个交点。上式右侧随 $n$ 衰减，在右交点有
$$
 \frac{n(K_A-K_B)}{(\log n)^2}\longrightarrow (2-c_\infty)(c_\infty-1),
 \qquad c_\infty=1.5936242600\ldots,\qquad c_\infty=2(1-e^{-c_\infty}) .
$$

**一个限制。** 在同一张幸存图中，可以同时统计两类可删边对及删去它们以后的关键冲击数。对每个 $n\ge19$，即使固定度数序列、两类可删对数的期望和打平等式，仍能在辅助分布中得到相反的关键冲击数比较。剩余证明必须使用更多信息，例如原冲击模型赋予不同图的实际权重。这个构造只排除一类证明方法。

## 怎样核查

| 页码 | 推导 | 重点 |
|---|---|---|
| 2–5 | [等优点的定量导数比较](TIE.md) | 用 $R_Kt^2$ 归一化，先控制函数值再控制局部导数。第 6 节给出交点从下方接近极限的双侧界。 |
| 6–7 | [搜索起点的阶乘矩](ROOT.md) | 用首尾两段搜索记录与泊松变量比较，显式控制条件概率的导数。 |
| 8–10 | [两条缺边的局部展开](LOCAL.md) | 控制空图概率比及其导数。保留标记重复命中同一条边的影响。 |
| 11–13 | [条件分布与协方差](TRANSFER.md) | 粗组用于较大区间的函数值，细组只用于交点附近。求导时不移动分组边界。 |
| 14–16 | [可删边对的比较及其局限](MARKS.md) | 一张随机图上的精确式、同度数构造、9 至 18 点的严格数值区间。 |

依赖的前作包括[关键冲击数](../uniform/SLOPE.md)、[行和恒等式](../uniform/LEFT.md)、[右端判号](../uniform/TAIL.md)、[左端判号](../pivot/BFS.md)、[空图概率与搜索指数矩](../pivot/DEGREE.md)。门槛的推导不需要对旧[渐近证明](../CONNECTIVITY.md)中未给出常数的余项求导。

在本目录运行，使用 Python 3.12 标准库并保留断言。

~~~bash
python -I -B check.py
python -I -B audit.py
python -I -B obstruction.py
python -I -B finite.py
~~~

- [check.py](check.py) 用有理数和指数级数的上界检查参数、尾项及导数差中的数值常数。规模变化的单调性及各概率不等式须按正文核查。该脚本没有穷举所有规模。
- [audit.py](audit.py) 对 4 至 6 点的 27,470 张连通标号图，比较搜索记录与图枚举的起点矩、导数、填边条件矩。另在 $p=1/2$ 用触发边集的并运算做动态规划，在 33,856 个图上比较单图质量、对数导数乘质量，并比较两类可删边对的关键冲击数和直接求导。没有用到大规模的近似。
- [obstruction.py](obstruction.py) 对 19、20、25、36 点的四个构造，直接尝试相邻冲击并判断连通，检查两种辅助分布的符号。这里没有计算这些规模的完整可靠度多项式。
- [finite.py](finite.py) 使用前作的 [9 至 14 点](../finite/README.md)、[15 至 16 点](../reversals/BLOCKS.md)、[17 点](../uniform/MARK.md)、[18 点](../pivot/ORIENT.md) 的整数系数。先用小数建议区间，再用整数和有理数给出端点符号及导数差上下界。与根数证书共用这些输入。归一化的导数差在这十个规模上递增，未据此外推。

前作常数和 18 点证书可在本目录另运行以下命令。更长的从头生成步骤见[上一轮清单](../pivot/README.md)。

~~~bash
python -I -B ../first_crossing.py
python -I -B ../uniform/constants.py
python -I -B ../pivot/bounds.py
python -I -B ../pivot/breadth.py
python -I -B ../pivot/verify.py
~~~

中文稿使用 XeLaTeX、Noto Serif CJK SC、Noto Sans CJK SC 和 DejaVu Sans Mono。由已存源文件独立生成时，将输出放到新的临时目录。

~~~bash
out=$(mktemp -d)
for pass in 1 2; do
    xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory="$out" Tie-zh.tex
done
~~~
