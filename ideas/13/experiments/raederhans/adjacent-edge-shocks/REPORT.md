# 相邻边共同失效下的全区间最优图

[结论与阅读顺序](README.md) · [分类证明](THEORY.md) · [缺两条边](TWO_EDGES.md) · [有限证书](CERTIFICATES.md) · [交点总览](CROSSINGS.md) · [相对优势](PEAK.md) · [协方差](COVARIANCE.md)

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 13 的网络极值相关选题 · raederhans · adjacent-edge-shocks |
| 类型和进度 | 独立理论选题。分类和充分大规模双交叉的候选证明、逐阶证书、显式区间证明，待外部复核 |
| 关联任务 | 探索共同原因失效下的最优网络，判断近正则猜想和概率区间内部的反转。未另开 Issue |
| 基线版本 | 5b84eb771183c176c5479392019ec29b0bc8ecdd。最初选题快照为 45760017fa46b07558ee42b697abf340f2660e8b |
| builds_on | [Romero，arXiv:2612.20479v1](https://arxiv.org/html/2612.20479v1) 的模型、引理 5、定理 8 和 11。沿用仓库既有网络选题入口，研究目标为全端连通，独立于三起点披露协议 |
| 工具与分工 | 组合证明、精确整数多项式、树和有理数界。Python 3.12.10 标准库复算，另以不同的冲击集合和边子集计数方式交叉复核 |

## 2026-12-22　分类稿与缺两边的两种冲击设定

接续 [PR #7](https://github.com/lania02/collective-decision-lab/pull/7)，起点 4fb697aa9a8762aaaa1a39b1331048319e0ad88e，主线仍为上表所列版本。沿用分支 13/raederhans/adjacent-edge-shocks。按[上轮计划](PAPER.md)组织[英文稿](paper/AdjacentPairs.pdf)，附[源文件](paper/AdjacentPairs.tex)和[中文导读、完整命令及预期输出](paper/README.md)。这是探索性理论工作，复核为作者侧自检。工具为 Codex、Python 3.12.14 标准库、g++ 14.2.0 和 pdfLaTeX。算法均为确定性计数，无随机种子。

- **原模型。** 重推端点、参数分支和缺两边界。在六点三档边数上从 9,307 张连通标号图得到 43 个同构类，对 40 个对手验证全区间严格比较。独立编写的有根森林递推与原收缩法给出相同的 69 个有理数。九点是 23 个归一化余量的最小值，原始扣减不足，单圈修正后为 $45027997/50331648$。
- **缺两边的扩展。** 若按图等分固定总强度，首次出现反转的规模由九点变成六点。允许每条边另以任意固定概率 $s\in(0,1]$ 独立存活时，这两道门槛均保留。两种设定从各自门槛至十一点都有覆盖整个 $s$ 区间的双交点证书。十二至十四点仅核验 $s=1$。高可靠度的 [18 个目标比较](paper/targets.csv)均支持缺边分开。
- **复算差异。** 在本目录运行下列命令。旧递推只增加可选的双变量索引，默认输出保持不变。八至十一点的一元重建与存档逐项一致。四至八点的边子集法与连通分支法共核对 12,997 个双变量表项，八点另与分拆反演一致。九至十一点双变量表使用分拆反演，核对了一元特化。十二至十四点本轮沿用旧系数，未以其他方法重建。交点判据逐行检查变号，还要排除非负混合后的额外变号。此前一元证书先约去了端点因子，第 14 节表格使用未约去因子的指标。
- **文献和边界。** 12 月 22 日核对 [Romero v1](https://arxiv.org/abs/2612.20479) 的第 4、5 节及模型范围。第 1 页标出引用结果。尚未完成外部独立评审或全面优先权核查。请下一位复核者先检查第 3 至 9 节等号条件和第 10 至 14 节的两类反转证明。未将混合模型推广到其他边预算，未以有限次数检验代替全称根数证明。

~~~bash
python -I -B paper/audit.py --compare
python -I -B paper/mixed.py
python -I -B paper/rebuild.py 8 9 10 11 --cache 72000
python -I -B finite/packed_crossings.py 8 9 10 11 --verify-existing
out=$(mktemp -d)
python -I -B paper/targets.py > "$out/targets.csv"
cmp paper/targets.csv "$out/targets.csv"
~~~

## 2026-12-21　原模型研究记录

### 假设与判据

固定连通无向简单图的点数与边数。每对相邻边各有独立冲击，发生时共同删除该对。$p$ 表示每项冲击不发生的概率。要求同一图对整个 $0<p<1$ 连通概率最大。用两端的严格冲突或内部有理点的严格反向比较排除全区间优胜者。正例要求对所有竞争图证明全区间非劣，其中涉及多项式的有限档给出系数证书。

### 方法与复算

本次为探索性推导。复算从仓库根目录执行，保留断言。计算为确定性枚举。逐阶证书在本目录内，另可按[复算方法](finite/README.md)重建各阶完整系数。

~~~bash
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/witnesses.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/tree_bounds.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/small.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/small.py --nine
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/finite/verify_certificates.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/finite/extrema.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/check_window.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/check_covariance.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/first_crossing.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/middle.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/check_identities.py
python -I -B ideas/13/experiments/raederhans/adjacent-edge-shocks/check_coupling.py
~~~

### 结果与差异

原文分类到环秩 2。新增环秩 3 的唯一最优图、稀疏和稠密非存在区间、近完全图反转及所有小规模例外，见[主定理](THEORY.md)。若成立，原文近正则猜想直接随之成立。三张六点例外正图共比较 40 个对手。缺两边时，4 至 8 点的匹配缺边图严格获胜。9 点起在 $p=1/2$ 有反向比较，9 至 31 点逐一验证精确余量，32 点起给出统一证明。9 至 14 点的两个交点以变号次数和有理端点证明。10 至 31 点校验了整个左半区所需的导数下界，14 至 55 点校验了整个中间区的正系数证书，更大规模分别由统一计数界处理。对 $n\ge14$，所有非首根满足 $\max\{0.7,n^{-3/n}\}<p<1-1/(125n)$。

对充分大的 $n$，五段分析共同给出恰好两个简单根。首根来自近星形生成树的计数，第二根由给定连通时的度方差与完整宿主单边存活率之间的关系定位。临界常数是 $c=2(1-e^{-c})$ 的唯一正根。上面的有限检查验证多项式和特定计数，不验证渐近论证本身。

对概率比 $R_B/R_A$，进一步推导了充分大规模下全局最大点的唯一性、最大比值的常数修正和两段过渡尺度。证明使用固定漏点集的有根森林计数，在峰值附近控制复邻域上的误差。另用两图已知系数对比值导数作独立变号检验。临界窗口的概率恒等式和广度优先搜索矩公式在小图上用独立冲击枚举和边集枚举核对。

对每个 $n\ge9$，均值差有一根，协方差和差、存活边数方差差各有两根。先按公共端点分组求精确多项式，再用变号与平移排除额外根。五个交点的次序在 13 点、14 点发生改变。9 至 14 点的第二个连通交点仍在五个统计量交点之前。以 4 至 40 点的标号宿主逐对计数，148 组有理数比较全部一致。

14 点的两张图分别给出 1044 次和 1045 次多项式。去掉 $p^{229}(1-p)^6$ 后，差的次数为 810。变换后仅在 168 至 169、644 至 645 两处变号。两根和两驻点均有独立于浮点绘图的有理区间。该阶由紧凑整数消元生成一次，后续按保存的多项式复查计数约束、根数和极值，未用第二套算法重建全部系数。

### 失败尝试与边界

按冲击位置直接交换两条缺边无法保连通。若集中失效重复删除同一条边，改为分散失效可能恰好切断两条不同的桥接边。只看概率两端也会把九点缺两边的情形判错。用生成树和直接扣掉全部额外存活边的期望，在九点时差下界仍为负。按单圈图的生成树数修正后才足够。集合数量只用于确定性比较，同图下不同冲击组合不能当作独立样本。

### 交接

[论文判断与复核计划](PAPER.md)列出分类稿的证明依赖、独立复核清单、后续交点研究与工程比较的边界，并附 14 点峰值附近绝对概率的复算示例。

分类可先重推主文第 2 节的最小度引理和缺两边证明的式 (1)。交点部分建议优先核查[临界窗口](CONNECTIVITY.md)的式 (6)、(8)、(13) 和 (16)。尚缺连接逐阶证书与充分大规模定理的有效门槛，任意规模的第二根唯一性仍开放。共享索引、方向初设、前作和数据未改动。
