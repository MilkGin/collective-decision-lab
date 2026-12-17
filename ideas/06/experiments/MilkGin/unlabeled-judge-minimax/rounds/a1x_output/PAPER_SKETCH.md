# PAPER_SKETCH.md — 无标签评审聚合的精确 minimax 极限与审计代价（论文提纲）

> 状态标注图例：
> **[已证]** 有完整数学证明或精确可验证书；**[有界]** 有严格证书上下界但未闭合；
> **[猜想/待补]** 未证明，仅列问题或研究计划；**[未做]** 本轮明确未执行。
> 所有引用的数值与 `certificates2.json` / `REPORT2.md` 一致；浮点只作展示，不作结论。

## 0. 建议题目与摘要

**题目（工作稿）**：*Exact Limits of Unlabeled Judge Aggregation: Deterministic Thresholds,
Certified Randomized Bounds, and the Price of Audit Labels*
（无标签评审聚合的精确极限：确定性阈值、可验证随机化界与审计标签代价）

**摘要要点**：
评审者只看得到评委投票的完整联合分布 \(p=P(V)\)，看不到真值 \(Y\)，也不知道每个状态
\(v\) 中 \(u_v=P(Y=1,V=v)\) 与 \(w_v=P(Y=0,V=v)\) 的分解，但知道每个评委准确率
\(\ge3/5\) 且先验平衡 \(P(Y=1)=1/2\)。在此模型下：
(1) 我们给出 \(K=2\) floor/无 floor 的精确全局值；
(2) 证明对所有 \(K\ge3\) 确定性联合 minimax regret 精确等于 \(2/5\)；
(3) 对 \(K=3\) floor 随机化，把全局值从第一轮的 \([0.20779754,2/7]\) 收紧为
\([0.20779754,0.23988453]\)，上界由显式 530 叶有理决策树规则与逐叶精确 LP 对偶证书验证；
(4) 给出一般 \(K\) 随机化的统一界 \([1/5,2/5]\)，并指出与 arXiv:2612.11523
两世界子博弈值 \(1/20\) 的本质差距。

---

## 1. 模型与定义（冻结，沿用第一轮）

- \(K\) 个二元评委，状态 \(v\in\{0,1\}^K\) 字典序；world 用
  \(u_v=P(Y=1,V=v)\)、\(w_v=P(Y=0,V=v)\) 编码，观测 \(p_v=u_v+w_v\)。
- 动作集 \(\mathcal A_K=\{\mathrm{MAJ},J_1,\dots,J_K\}\)；偶数 \(K\) 时 MAJ 平票公平硬币。
  动作准确率 \(\mathrm{acc}_a=\sum_v[u_vs_a(v)+w_v(1-s_a(v))]\)，
  regret \(R_a=\max_b\mathrm{acc}_b-\mathrm{acc}_a\)。
- floor world 类 \(\mathcal W_K\)：\(u,w\ge0\)，\(\sum(u+w)=1\)，\(\sum u=1/2\)，
  \(\mathrm{Acc}_i\ge3/5\)（所有评委）；无 floor 类 \(\mathcal W_K^0\) 去掉最后一条。
- 规则 \(q:\mathcal P_K\to\Delta(\mathcal A_K)\) 只依赖 \(p\)；
  全局值 \(V_K^{\mathrm{rand}}=\sup_{p\in\mathcal P_K}V_K(p)\)，
  \(V_K^{\mathrm{det}}=\sup_{p\in\mathcal P_K}D_K(p)\)。
- 两世界子博弈 \(\mathcal T\) 仅含固定两个 world \(W_1,W_2\) 且共享同一 \(p\)；
  子博弈值与全局值严格区分（禁止把 \(1/20\) 当全局值）。

---

## 2. 定理与证明提纲

### 2.1 基线：两世界子博弈见证 **[已证]**

**引理 1（Theorem 2 见证，精确）** 存在两个 3-judge world \(W_1,W_2\in\mathcal W_3\)
共享同一
\[
p=(21,11,3,10,4,5,3,3)/60,
\]
每个评委准确率 \(>3/5\)，使得在两世界子博弈上
\[
V^{\mathrm{det}}_{\mathcal T}=\frac1{10},\qquad
V^{\mathrm{rand}}_{\mathcal T}=\frac1{20}.
\]
- 证明要点：直接计算两 world 下各动作准确率与 regret；确定性下界由每一动作在至少一
  world 的 regret 检验；随机化下界由两 world 平均 regret 的线性规划对偶；
  上界由显式混合（如 \(q=(1/2,0,0,1/2)\) 等）验证。证书：`witness_round1`
  （`certificates.json` / `certificates2.json` 基线）。
- 备注：W2 的 MAJ 准确率可低于单个评委（原文“majority hurts”现象），但子博弈值
  \(1/20\) 不是全局值。

### 2.2 小 K 精确值 **[已证]**

**命题 1（K=2）** 在 \(\mathcal W_2\) 上，确定性/随机化全局值均 \(=1/5\)；
在 \(\mathcal W_2^0\) 上均 \(=1/2\)。
证书：第一轮 `K2_floor_det/rand`、`K2_nofloor_det/rand`（本轮 `baseline_check` 复验 PASS）。

**命题 2（K=3 确定性，原第一轮结果）** 在 \(\mathcal W_3\) 上
\(V^{\mathrm{det}}_3=2/5\)；在 \(\mathcal W_3^0\) 上 \(V^{\mathrm{det}}_3=1\)，
\(V^{\mathrm{rand}}_3\in[1/2,2/3]\) **[有界]**。
证书：`K3_floor_det`、`K3_nofloor_det`、`K3_nofloor_rand`（基线复验）。

### 2.3 一般 K 确定性精确阈值 **[已证，本轮新定理]**

**定理 1（确定性一般 K）** 对所有 \(K\ge3\)，
\[
V^{\mathrm{det}}_K=\frac25.
\]

**证明**：
1. **上界**：取常动作规则 \(q=J_1\)。任意 world 中 \(\max_b\mathrm{acc}_b\le1\)，
   floor 给 \(\mathrm{acc}_{J_1}\ge3/5\)，故 \(R_{J_1}\le1-3/5=2/5\)；
   与 \(K\) 无关。
   等价地，对每个 \(b\)，令 \(\lambda\) 在 \(\sum u\le1/2\)、\(\sum w\le1/2\)
   与 \(-c_{J_1}\cdot z\le-3/5\) 三行取 1，在坐标非负行取 \(1-c^{(b)}_k\ge0\)；
   则 \(G^\top\lambda=c^{(b)}-c^{(J_1)}\)，且
   \(\lambda\cdot g=1/2+1/2-3/5=2/5\)。
2. **下界**：对任意 \(K\ge3\)，令前 \(K-1\) 个评委始终同投块位 \(b\)、最后评委投 \(c\)，
   仅支持四个状态
   \(0^K,\ 0^{K-1}1,\ 1^{K-1}0,\ 1^K\)，共享质量
   \(p=(3/10,1/5,1/5,3/10)\)。构造 \(W_1,W_2\in\mathcal W_K\)：
   - \(W_1\)：\(u_{0^{K-1}1}=1/5,\ u_{1^K}=3/10;\;
     w_{0^K}=3/10,\ w_{1^{K-1}0}=1/5\)；
   - \(W_2\)：\(u_{1^{K-1}0}=1/5,\ u_{1^K}=3/10;\;
     w_{0^K}=3/10,\ w_{0^{K-1}1}=1/5\)。
   其余为 0。因 \(K-1\ge2\)，MAJ 恒等于块位 \(b\)，故 MAJ 与前 \(K-1\) 个评委动作相同。
   在 \(W_1\)：集团/MAJ 准确率 \(3/5\)，最后评委 \(1\)，regret 分别为 \(2/5,2/5,0\)；
   在 \(W_2\)：集团/MAJ 准确率 \(1\)，最后评委 \(3/5\)，regret 分别为 \(0,0,2/5\)。
   所有评委准确率 \(\ge3/5\)。因此每个确定性动作在某一 world 的 regret \(\ge2/5\)。
3. 合并得 \(V^{\mathrm{det}}_K=2/5\)。

**有限实例证书**：`K4_floor_det`、`K5_floor_det`、`K6_floor_det` 均 `exact=true`，
lower=`det_worlds`（上述 4 状态构造），upper=`const_rule`（\(q=J_1\) 的解析对偶）。
注意：有限 K 证书仅作实例；对所有 K 的结论由上述 1–2 步统一证明给出。

### 2.4 K=3 floor 随机化全局值：严格界 **[有界，本轮改进]**

**定理 2（K=3 floor 随机化界）**
\[
\frac{22-4\sqrt{10}}{45}\approx0.2077975413
\;\le\; V^{\mathrm{rand}}_{3} \;\le\;
\frac{149927829}{625000000}=0.2398845264 < 0.24.
\]

- **下界**：第一轮 \(\mathbb Q(\sqrt{10})\) 对手分布（3 worlds，权重为代数数对
  \((1/6+\sqrt{10}/12,\ 2/3-\sqrt{10}/6,\ 1/6+\sqrt{10}/12)\)；
  精确证书 `lower.type=qsqrt10_adversary`）
  给出 \(L=(22-4\sqrt{10})/45\)；另有严格有理下界
  \(26284311/126490000\approx0.2077975413\)（`aux_rational_lower`）。
  此处仅更新上界，下界证书复验 PASS。
- **上界**：显式 530 叶决策树规则 \(q^\ast(p)\)：
  - 内部节点 \(c\cdot p\le d\)，\(c\) 取自 8 个坐标、28 个差、28 个和共 64 个法向量，
    \(d\) 为 4 位小数有理数；叶子 \(q\in\Delta_4\) 为公分母 \(10^5\)（必要时 \(10^6\)）有理数。
  - 例如根测试 \(p_0+p_7\le103/400\)，左孩子叶子直接取 \(q=(1,0,0,0)\)。
  - 对每个叶子、每个 \(b=0..3\) 给 \(\lambda^{(b)}\ge0\)，验证器逐项检查
    \(G^\top\lambda^{(b)}=c^{(b)}-\sum_aq_ac^{(a)}\)、\(\lambda^{(b)}\cdot g\le U\)，
    且最大对偶值精确等于 \(U=149927829/625000000\)；530 叶覆盖全空间（路径互斥完备）。
    完整证书：`K3_floor_rand.upper`（`type=decision_tree_rule`）。
- **状态**：未闭合；\(U-L\approx0.03208699\)。不声称定理 2 的端点为真实全局值。

**猜想 1 [猜想/待补]** 真实值 \(V^{\mathrm{rand}}_3\) 严格位于
\((L,U)\) 内部，且最优规则需要无穷或半代数分片而非有限常数决策树；
或至少存在比 530 叶更紧的有限分片。未证明。

### 2.5 一般 K 随机化：统一界与开放问题

**命题 3（一般 K 随机化平凡界）[已证]** 对所有 \(K\ge3\)，
\[
\frac15\le V^{\mathrm{rand}}_K\le\frac25.
\]
- 上界：随机化规则包含确定性规则（或取常规则 \(J_1\)），故 \(\le2/5\)。
- 下界：在定理 1 的同一对 \(W_1,W_2\) 上，任意随机规则在共享 \(p\) 处为混合 \(q\)；
  仅最后评委与集团/MAJ 有非零 regret，分别为
  \(\frac25(1-q_{\text{last}})\) 与 \(\frac25 q_{\text{last}}\)；
  最优混合 \(q_{\text{last}}=1/2\) 给出 max \(=1/5\)。

**已知更紧的有限 K 基线界 [有界]**（本轮未改进）：
- K=4 floor rand：\([60831042919/244527865000,\ 2/5]\approx[0.24876937,0.4]\)；
- K=5 floor rand：\([475267307357/2331950030000,\ 2/5]\approx[0.20380681,0.4]\)。

**开放问题 1 [猜想/待补]** 是否存在关于 K 的简单精确公式？
\(V^{\mathrm{rand}}_K\) 的 \(K\to\infty\) 极限是什么（0、1/5、其他）？衰减/收敛阶？
最优规则是否总可取只依赖对称化/排序统计量的形式？均未证明。

### 2.6 审计标签版本 **[未做]**

冻结模型：规则见精确 \(p\) 与 \(m\) 个 i.i.d. \((Y^t,V^t)\sim P\)，风险
\(\inf_{\text{rule}}\sup_{P\in\mathcal W_K}\mathbb E[\text{regret}]\)（期望含抽样与规则随机化）。
- 本轮未得到小 \(m\) 精确值/上下界证书；未证明 \(m\to\infty\) 衰减率；
  未与 plug-in 规则做严格比较。`results2.csv` 标 `not_done`。
- 可列入论文 future work 的待证问题 **[待补]**：
  (a) \(m=0\) 退化为无标签全局值（本报告定理 2/定理 1 等）；
  (b) 固定满支持 \(P\) 下经验频率的 plug-in 规则的几乎必然一致性（仅定性观察，未给统一 minimax 率）；
  (c) 自适应选评委查询变体单列为开放变体。

---

## 3. 与 arXiv:2612.11523 Theorem 2 的关系

**原文信息（检索截至 2026-12-16）**：arXiv:2612.11523 v1（提交 2026-12-07），
*When Majority Vote Hurts: LLM-Judge Panels Can Trail a Single Judge under Frozen
Evaluation Protocols*，Zijia Wang, Linfeng He, Wenhao Hui, Haoran Liu, Yufei Luo，
cs.MA，AAAI-27 Main Track；页面未显示 v2。
来源：`https://arxiv.org/abs/2612.11523`，`https://arxiv.org/html/2612.11523v1`。
`general_search` 检索标题/编号/引文未发现后续版本（非穷尽引文索引，检索范围有限）。

**与本文的差异**：
1. **对象不同（关键）**：原文 Theorem 2 是两个 3-judge world 共享同一 \(p\) 的
   **两世界子博弈**，结论为任意随机 vote-only global rule worst regret \(\ge1/20\)，
   确定性 \(\ge1/10\)，且明确限于两世界/global commitment，不覆盖 query-adaptive routing。
   我们把 **全局 world 类 \(\mathcal W_3\)**（所有满足平衡先验与 floor 的 world）
   作为对手域：第一轮见证仍给子博弈值 \(1/10,1/20\)，但全局随机化下界已是
   \((22-4\sqrt{10})/45\approx0.2078\)，是本下界的 4 倍以上；上界证明可做到
   \(0.23988453\)，即真实全局值远大于 \(1/20\)。
2. **确定性一般 K**：原文没有“对所有 \(K\ge3\) 确定性全局值精确等于 \(2/5\)”的定理；
   我们给出统一上下界证明（§2.3），并附 K=4,5,6 精确证书。
3. **显式可验证规则**：原文的 Theorem 2 下界不需要构造 p-依赖规则；我们给出
   530 叶有理决策树 \(q^\ast(p)\) 及逐叶 LP 对偶证书，覆盖全部可行域，非抽样。
4. **审计标签**：原文未处理 \(m\) 个带真值审计标签的版本；本轮列为开放问题（未做）。
5. **对原文隐含预期的修正**：我们不推翻 Theorem 2 的数学陈述（子博弈值 \(1/20\)
   仍成立且被独立验证），但若把两世界子博弈界解读为全局可保证水平或全局最优值，
   则被本文全局界否定：全局随机化值至少 \(0.2078\)，且确定性阈值是 \(2/5\)。
   另外，若原文的“global rule”只指与 \(p\) 无关的常混合，则我们的 \(p\)-依赖规则
   \(q^\ast(p)\) 是其严格扩张；在两世界共享 \(p\) 时任意 \(q^\ast(p)\) 退化为固定混合，
   仍满足 Theorem 2 的 \(\ge1/20\) 下界，两者完全一致、无矛盾。

---

## 4. 与仓库方向 06 / 11 的连接（论文叙事）

- **06（评审换届负结果）**：换届/换评委集合会改变可观测 \(p\) 下的可行分解集合；
  关键词“同一 \(p\) 下不同世界不可区分”正是本文 minimax 下界的来源。
  论文中可把 06 的负结果定位为“标签不可见时，同一投票分布可以承载不同真值机制”，
  而本文把这种不可区分性量化为精确 minimax regret（如 \(K=2\) 精确 \(1/5\)，
  \(K\ge3\) 确定性精确 \(2/5\)，\(K=3\) 随机化严格界）。
- **11（审计标签）**：本文冻结模型给出 \(m=0\) 时的精确基线；增加 \(m\) 个带真值
  \((Y^t,V^t)\) 样本可打破同一 \(p\) 下 \(u/w\) 分解的不可区分性。本轮 P3 未做，
  论文中将作为“审计代价”主要 open direction：小 \(m\) 的精确界、
  \(m\to\infty\) 的 minimax 衰减率、与 plug-in 规则比较，以及自适应查询变体。
- 论文标题中的 “Price of Audit Labels” 对应比较：无标签全局值（本文精确/严格界）
  vs 有 \(m\) 个审计标签时的 minimax 风险下降；本轮仅给出问题定义与 \(m=0\) 基线，
  不写任何未证衰减率。

---

## 5. 证明与证书清单（对应交付物）

| 命题 | 状态 | 证书位置 |
|---|---|---|
| Theorem 2 见证 det/rand 子博弈 | 已证 | `baseline_check.witness` / `witness_round1` |
| K=2 floor det/rand = 1/5；nofloor = 1/2 | 已证 | `baseline_check.items` |
| K=3 floor det = 2/5；nofloor det=1, rand∈[1/2,2/3] | 已证/有界 | `baseline_check.items` |
| K=3 floor rand 下界 \((22-4√10)/45\) + 有理 aux | 已证 (Qsqrt10) | 新条目 `K3_floor_rand.lower` |
| K=3 floor rand 上界 149927829/625000000（530 叶树） | 已证（精确对偶） | 新条目 `K3_floor_rand.upper` |
| 一般 K≥3 确定性全局值 2/5 | 已证（统一证明） | 文本 §2.3；K=4/5/6 精确证书 `K4/K5/K6_floor_det` |
| 一般 K≥3 随机化 [1/5,2/5] | 已证（平凡界） | 文本 §2.5（未单独入 JSON） |
| K=4/K=5 随机化基线区间 | 有界（未改进） | `baseline_check.items` |
| 审计标签 m 版本 | 未做 | `results2.csv` `status=not_done` |
| 最优规则结构刻画 | 猜想/开放 | §2.5 开放问题 1 |
| Lean 形式化 | 未做（可选） | — |

复现：`python solve2.py`（语义等价重建 `certificates2.json`）；
`python verify_cert2.py`（纯标准库精确验证，全部 PASS）。