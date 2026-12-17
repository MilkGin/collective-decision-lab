# PLAN.md — 卡 A1-X：无标签选评委的完整 minimax 理论（第二轮冻结计划）

> 本文件在第二轮任何新计算、任何新数值结果产生之前写定。定义、动作集合、world 类、floor=3/5、
> 两世界子博弈与全局的区分沿用第一轮 `PLAN.md`，不改动。

## 0. 基线复核与文档修复（最先做）

- 第一轮交付物位于 `D:\do\cards\a1-unlabeled-judge-regret\doubao_output\`。
- 修复第一轮 `REPORT.md` §2 两处 w 向量笔误：
  - W1: $w=(16,7,3,0,3,1,0,0)/60$；W2: $w=(20,1,0,6,1,2,0,0)/60$；
  - 在 `solve.py` 顶部与 `REPORT.md` 明确注明：第一轮下界 world/权重候选来自硬编码 `PAYLOAD`（由云端搜索得到并精确验证），
    并非脚本内搜索；`solve.py` 可重跑生成 JSON 语义相等的 `certificates.json`，上界对偶乘子由脚本内 scipy 求候选后精确有理化。
- 用独立审计脚本或第一轮 `verify_cert.py` 复核第一轮 14 项 + 见证仍全 PASS。

## 1. 冻结的定义（沿用第一轮，不得改）

- $K$ 个二元评委，状态 $v\in\{0,1\}^K$ 按字典序编号（第一位是评委 1）；world 编码
  $u_v=P(Y=1,V=v)$，$w_v=P(Y=0,V=v)$，$p_v=u_v+w_v$。
- 动作序固定为 $\mathrm{MAJ},J_1,\dots,J_K$；MAJ 平票公平硬币（$K$ 偶数），$s_{J_i}(v)=v_i$；
  $\mathrm{acc}_a=\sum_v[u_v s_a(v)+w_v(1-s_a(v))]$；$R_a=\max_b\mathrm{acc}_b-\mathrm{acc}_a$。
- 主 world 类 $\mathcal W_K$：$u,w\ge0$，$\sum(u+w)=1$，$\sum u=1/2$，$\mathrm{Acc}_i\ge3/5$（所有 $i$）。
- 无下限变体 $\mathcal W_K^0$：去掉 $\mathrm{Acc}_i\ge3/5$。
- 两世界子博弈 $\mathcal T$：仅 Theorem 2 的 $W_1,W_2$，只称子博弈值。
- 可观测信息为完整联合投票分布 $p=u+w$；规则为 $q:\mathcal P_K\to\Delta(\mathcal A_K)$（确定性规则为单点）。
- 值：$V^{\mathrm{rand}}_K=\sup_{p\in\mathcal P_K}V_K(p)$，$V^{\mathrm{det}}_K=\sup_{p\in\mathcal P_K}D_K(p)$，
  其中 $V_K(p),D_K(p)$ 为第一轮 PLAN §1.4 的逐点 LP 值。
- 不得把子博弈值、有限样本规则或启发式数值冒充全局值。

## 2. 本轮问题与优先级

### P1（核心）：闭合或收紧 K=3 floor 3/5 随机化全局值

- 目标：给出显式最优/更优规则 $q(p)$（分片常数决策树形式，每节点有理线性判定 $c\cdot p\le d$，叶子给有理 $q$），
  覆盖整个 $\mathcal W_3$ 的 LP 对偶乘子证书；下界用显式对手分布（Q(√10) 或有理）。
- 闭合判据：存在精确相等且可验证的 L=U；若 L 为无理代数数，上界证书须用精确代数数域或代数不等式，不能用浮点。
- 若不能闭合：交付比第一轮更紧的严格界（上界 < 2/7 或下界 > (22−4√10)/45），优先把上界压到 < 0.24
  （或下界抬到 > 0.23 并说明卡点），且上界证书逐分支覆盖全部可行域、验证器逐项核验。
- 停止条件：若合理努力内无法闭合，明确写 `bounded` 并给出失败尝试与瓶颈分析，不编造。

### P2：一般 K

- 确定性：尝试证明或证伪第一轮猜想「对所有 K≥3，floor 3/5 确定性全局值 = 2/5」。
  - 上界 2/5 已由常动作规则对偶证书对 K=3,4,5 验证；本轮尝试给出对所有 K 的统一证明或对更大 K 的证书。
  - 下界：尝试构造对所有 K 有效的共享 p world 族使每个动作 regret≥2/5；或找 K=4/5 反例/精确值。
  - 未证部分必须标 `conjecture`；有限 K 验证不得冒充对所有 K 的证明。
- 随机化：尝试收紧 K=4、5 区间；尝试一般 K 渐近界/公式；无证明则标未闭合或猜想。
- 最优规则结构：描述并验证可检的性质（如是否依赖排序/对称化统计量）；无证明标观察/猜想。

### P3：审计标签版本（第二优先）

- 沿用第一轮 PLAN §1.6 冻结模型：规则见精确 p 与 $m$ 个 i.i.d. 样本 $(Y^t,V^t)\sim P$（全部评委与真值可见，
  不混入自适应选评委），风险 $\inf_{\text{rule}}\sup_{P\in\mathcal W_K}\mathbb E[\text{regret}]$。
- 目标：K=2、K=3 floor 下小 $m$ 的精确值或严格上下界；$m\to\infty$ 衰减率与 plug-in 规则比较。
- 做不完明确标「未做」；任何数字必须有精确证书或标探索。

### P4：论文材料与撞车检查

- `PAPER_SKETCH.md`：定理/引理/证明提纲，标注已证/猜想/待补，写清与 arXiv:2612.11523 Theorem 2 的差异。
- 撞车检查：检索 arXiv:2612.11523 是否有 v2/后续；未联网/无法确认则在 REPORT 如实说明检索范围与结论。
- Lean 可选，不做不阻塞。

## 3. 证书格式（在冻结第一轮结构上扩展）

`certificates2.json` 顶层：`meta`, `witness_round1`, `baseline_check`, `items`。
每个 item：`id, K, floor, rule_type, scope, lower, upper, exact, status, value, note`。

- 下界类型沿用：`det_worlds`（同 p 的 worlds，验证 $\min_a\max_j R_a\ge L$）、
  `adversary_rand`（worlds + 有理 weights，验证 $L=E[M]-\sum_p\max_a\sum_{j:p_j=p}\lambda_j\mathrm{acc}_a$）、
  `qsqrt10_adversary`（p, worlds, weights 均为 (a,b) 对，纯 Fraction 判号与等式）。
- **上界分片规则类型 `decision_tree_rule`**（本轮新增）：
  - `tree`: 二叉树，内部节点 `{"test":[c_1..c_N,d],"left":子树,"right":子树}` 表示 $c\cdot p\le d$ 走 left，否则 right；
    叶子 `{"q":[q_0..q_K]}` 有理概率。
  - 每个叶子附 `dual`: 对每个 $b\in0..K$ 给出乘子 $\lambda^{(b)}\ge0$（以 `[index, num, den]` 非零项列表），
    约束由基础约束 $Gz\le g$（非负、先验/总和等式拆两不等式、floor）加上从根到该叶子的路径不等式组成
    （left 加 $c\cdot p\le d$，right 加 $-c\cdot p\le -d$；$c\cdot p$ 在 $z=(u,w)$ 上为 $(c,c)\cdot z$）。
  - 验证器检查：树是满二叉树、每个内部节点测试为有理数、叶子 q 为概率向量；对每个叶子，
    对每个 $b$ 检查 $G^\top\lambda^{(b)}=c^{(b)}(q)$ 坐标精确相等、$\lambda\ge0$、$\lambda\cdot g\le U$；
    因路径切分完整覆盖全空间且叶子互斥，所有可行 $z$ 落入唯一叶子，故 $\forall z\in\mathcal W_K$ 规则 regret$\le U$。
- 任何声称 `exact=true` 的条目必须有数值相等的上下界证书；`bounded` 条目必须 $L<U$；`conjecture` 不得写成 exact。

## 4. 判据与停止条件

- 每个数值由 `verify_cert2.py`（仅标准库 `fractions` 等，不调求解器、不 import solve2）PASS。
- `solve2.py` 重跑生成语义等价的 `certificates2.json`。
- 算不动/无法闭合：写明严格界、失败路径与卡点，不编造。
- 优先级：基线修复 → P1（分片树搜索+精确证书）→ P2（一般 K 确定性证明尝试 / K=4,5 收紧）→ P3（若时间不足标未做）→ P4 文档。

## 5. 变更记录

- （无；本计划冻结。）