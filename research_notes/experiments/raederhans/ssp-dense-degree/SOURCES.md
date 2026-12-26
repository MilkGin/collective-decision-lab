# 优先权检索与可主张的增量

2026 年 12 月 26 日检索。结论限定在能访问的公开记录。未见已经给出 $D(s)$ 的同题定理。原文写明高次方案未找到，最低次数的极值化和本次渐近问题是从这段说明继续提出的。未公开手稿、未索引的提交、其他语言及不同命名的等价定理仍可能遗漏。

## 同题判定

同时要求固定最优显式二阶 SSPRK$(s,2)$、固定原级点、复用各级导数、在整步上二阶精确、全局多项式、保留 $r=s-1$。已有任意这样的高次例子会影响存在性的优先权。若已有最低次数的上下界、精确表或极限常数，则按相应结论单独核对。仅凭标题含 “SSP” 和 “dense output” 不能认定重复。

## 原论文及后续

- **原始边界。** Ketcheson、Lóczi、Jangabylova、Kusmanov，Journal of Scientific Computing 71 (2017), 944–958。期刊版第 4.5 节与预印本 v2 的定理 6 一致。二次权重在 $s=2,3,4$ 时可行且唯一，$s\ge5$ 时不可行。紧接的备注 1 明确区分了 $D\ge3$ 的情况。第 3 节关于三阶精度的障碍并不排除低精度的高次权重。[期刊全文](https://www.davidketcheson.info/assets/papers/2017_dense.pdf#page=13) · [预印本第 4.5 节](https://arxiv.org/html/1605.02429v2#S4.SS5) · [DOI](https://doi.org/10.1007/s10915-016-0331-5)
- **勘误。** 作者列出式 (16)、小节标题、定理 5 的证明和附录 Shu–Osher 表示的修正。本次直接用式 (10)–(12)，在指定 $r$ 处重算了逆矩阵。未从定理 5 的旧证明外推。[作者勘误页](https://www.davidketcheson.info/papers/2017_dense/)
- **前向引文。** 通过 OpenAlex 的 W2351414116 检索，检索时返回 7 条。最接近的是 Izgin 的工作，涉及依赖解的修正 Patankar 方法和无条件正性。未从该列表找到固定基法下的最低次数。该索引覆盖有限。[前向引文查询](https://api.openalex.org/works?filter=cites:W2351414116) · [Izgin，2025](https://doi.org/10.1007/s42967-025-00480-8)
- **近期预印本。** 2026 年 10 月的相位型分布工作也把 RK 阶条件变为矩条件，核心结果是一般隐式方法的二、三阶 SSP 系数。11 月的非负系数工作涉及隐式二阶基法的上界等。4 月的松弛方法组合了正性与守恒条件。未见它们给出这里的 $D(s)$。概率解释本身已有先例。[相位型表示](https://arxiv.org/abs/2610.37425) · [非负系数的阶障碍与上界](https://arxiv.org/abs/2611.07981) · [正性保持松弛](https://arxiv.org/abs/2604.02308)

## 公开代码与协作记录

- **作者实现。** NodePy 的 SSPRK2(m) 在所查版本生成三列系数。第一行对应 $x-(m-1)x^2/m$，后行均为 $x^2/m$。这是原二次族。对 $m\ge5$，取 $x=m/[2(m-1)]$ 即违反满系数要求。实现二阶插值本身不等于承诺完整 SSP 步长。[固定版本源码](https://github.com/ketch/nodepy/blob/d5d4ebd7ff0a419e13e09ff039f3296c1d9c8484/nodepy/runge_kutta_method.py#L3562-L3604)
- **其他代码。** SciML 的相关 PR 添加三级二阶法。physverify 分别检查 SSP 系数与稠密输出的阶条件。dune-fem-dg 引用原文的命中靠近三阶精度实现。检查这些记录时未见一般极小次数结果。[SciML #5433](https://github.com/SciML/OrdinaryDiffEq.jl/pull/5433) · [physverify 文档](https://github.com/rcgiri-physics/physverify/blob/HEAD/docs/checks/runge-kutta.md) · [DUNE 代码](https://github.com/adedner/dune-fem-dg/blob/HEAD/python/dune/femdg/rk.py)
- **代码搜索回放。** 在本次 GitHub 代码索引中，组合 “SSPRK(s,2)” 与 “dense output” 返回 4 个文件，组合 “SSPRK2” 与 “b_dense” 返回 5 个文件。原文 arXiv 编号返回 35 个文件，包含书目命中。另查了论文作者名、SSP coefficient、continuous extension、Bernstein、TeX 和 Lean。按相关性核读命中，这些计数既不代表项目数也不代表穷尽检索。[级数与步内输出](https://github.com/search?q=%22SSPRK%28s%2C2%29%22+%22dense+output%22&type=code) · [权重实现](https://github.com/search?q=%22SSPRK2%22+%22b_dense%22&type=code)
- **提交本研究前的项目记录。** 2026 年 12 月 26 日，两个 main 同为 `5b84eb771183c176c5479392019ec29b0bc8ecdd`。核对了方向索引、文件关键词和含已关闭项在内的 Issue、PR。当时上游与个人仓库分别检出 12、7 个 PR，均无同题记录，两边 Issue 均为 0。链接指向随时间变化的列表。[上游](https://github.com/lania02/collective-decision-lab/pulls?q=is%3Apr) · [个人仓库](https://github.com/raederhans/collective-decision-lab/pulls?q=is%3Apr)

## 数学上的近邻

- Fejér 的非负三角多项式首系数界、正弦极值向量及最小分辨率多项式核均有前作。Kirschner 与 de Klerk 的第 2 节给出相应的核及其 $1-\cos(\pi/(r+2))$ 分辨率。本文重证所需不等式，另处理均值逐点无偏、整数格和倒数矩。[核多项式与半正定方法](https://arxiv.org/html/2203.05892v3#S2)
- Gavrea 型正算子能保持一次多项式，并有端点相关的局部化误差。正求积离散化也有先例。早期推导曾考虑用这条路线获得平方根量级。最终证明直接使用有限路径的谱分布，避免依赖这些算子的渐近矩估计。[Kopotun 等，第 2 节](https://arxiv.org/html/1602.07313v3#S2) · [Gavrea、Gonska、Kacsó，1998，定理 4–5](https://ictp.acad.ro/jnaat/journal/article/download/1998-vol27-no2-art8/Gavrea-Gonska-Kacso/623)

后续查重宜分别追踪 “positive linear polynomial operators preserving linear functions”、 “unbiased discrete sine kernel”、 “optimal local variance”、 “absolute monotonicity continuous Runge-Kutta extension” 和 “SSPRK dense output polynomial degree”。尤其需要区分经典谱不等式和本文在原级点上同时实现两个矩、严格处理取整及证明匹配下界的步骤。本轮不作首发认定。
