# REPORT3.md — A1-Y 第三轮结果报告

> 定义、动作集合、world 类、floor=3/5、两世界子博弈与全局的区分均沿用第一轮 `PLAN.md`，本轮未改动。
> 基线：第二轮 `a1x_output/`（`certificates2.json` SHA-256 已由 `verify_cert3.py` 校验并与 `baseline_ref` 一致；
> `verify_cert2.py` / `audit_a1x.py` 复核 PASS，第二轮结论未改写）。
> 所有机器可验证结论只使用精确有理数或 \(\mathbb Q(\sqrt{10})\) 代数数；浮点仅用于搜索候选，不作为定理或证书。

## 0. 交付物与基线

本轮交付于 `r3_output/`：

- `PLAN.md`（第三轮结果前冻结计划）
- `solve3.py`（内嵌压缩证书载荷 + 精确 Fraction 本地一致性检查；重跑生成语义等价 `certificates3.json`）
- `certificates3.json`（3 个第三轮证书条目 + 第二轮基线 SHA-256 引用）
- `verify_cert3.py`（仅标准库 `json/os/sys/hashlib/fractions`，不 import `solve3.py`、不调求解器）
- `results3.csv`（全部条目；未做项明确 `not_done`）
- `REPORT3.md`（本文件）
- `PAPER_SKETCH3.md`（论文提纲更新，含 06/11 连接）

本地复核命令（均已运行）：

- `python verify_cert3.py`：`ALL PASS: 3 round-3 certificate items`，同时 `baseline_ref sha256` 匹配。
- `python solve3.py --out tmp.json`：输出与 `certificates3.json` 语义相等（`json.load` 比较 `True`），
  本地精确检查全部树叶对偶与常规则对偶。
- 第二轮 `verify_cert2.py` / `audit_a1x.py` 未改动，保持 PASS。

## 1. P1：K=3 floor 3/5 随机化全局值收紧

### 1.1 下界（沿用第二轮，严格证书）

沿用第一轮/第二轮对手证书 `qsqrt10_adversary`（3 个 world，同一可观测 \(p\)，权重为
\(\mathbb Q(\sqrt{10})\) 元素，权重和为 1，各 world 满足先验 1/2 与 floor=3/5）：

\[
L_0=\frac{22-4\sqrt{10}}{45}\approx 0.20779754131836625 .
\]

另有严格有理辅助下界 `aux_rational_lower`：
\[
\frac{26284311}{126490000}\approx 0.2077975413076132 < L_0 .
\]

两者均由 `verify_cert3.py` 精确复核。下界本轮未提高：固定 \(p\) 的探索性 LP 在最坏候选
\(p_0\) 上给出与 \(L_0\) 相同的点值（浮点约 \(0.207797541318\)），多起点 hit-and-run /
pattern search 未找到超过 \(L_0\) 的可行 \(p\)；因此本轮仍不能声称 \(L_0\) 就是全局值。
这是数值证据，不是下界证明，已在 `PAPER_SKETCH3.md` 标为 **conjecture**。

### 1.2 上界（本轮新证书）

在第二轮 530 叶有理决策树规则基础上，本轮用更充分的候选法向量/阈值搜索与快速互补和方向
继续贪心细分，得到 **925 叶** 有理决策树规则。证书格式沿用第二轮 `decision_tree_rule`：

- 内节点 `test=[c_0..c_7,d]`：左支 \(\sum c_i p_i\le d\)，右支反之；阈值有理化为 5 位小数；
- 叶节点给出有理混合 \(q\in\Delta_4\)（公分母 \(10^5\) 或 \(10^6\)）与对 \(b=0,1,2,3\) 的
  精确有理 LP 对偶乘子 \(\lambda^{(b)}\ge0\)，满足
  \(G^\top\lambda^{(b)}=c_b-\sum_a q_a c_a\) 且 \(\lambda^{(b)}\cdot g\le U\)；
- 叶路径约束与 base constraints（非负、先验 1/2、floor）一起构成覆盖全部 \(\mathcal W_3\) 的分片；
- 无浮点比较、无抽样/网格兜底，全部 925 叶 × 4 个动作的等式/不等式逐项用 `Fraction` 验证。

精确上界：

\[
U_1=\frac{146784001}{625000000}=0.2348544016 .
\]

与第二轮比较：

\[
U_1=0.2348544016 < U_0=\frac{149927829}{625000000}=0.2398845264,
\]
\[
\mathrm{gap}_3 = U_1-L_0 \approx 0.02705686028163376
< \mathrm{gap}_2 = U_0-L_0 \approx 0.03208698508163374 .
\]

区间严格收紧约 \(0.0050301248\)（gap 降低约 15.7%）。但仍未闭合，也未达到任务
“gap \(\le0.01\)（理想 \(\le0.005\)）” 的目标；状态如实标 `bounded_improved_round3`，
`exact=false`。

### 1.3 失败路径与瓶颈（如实记录）

- 第二轮贪心树最坏叶的常数 \(q\) 叶界约 \(0.2399\)，但该叶内抽样点的逐点最优值
  \(V(p)\) 只有约 \(0.19\)–\(0.203\)；说明单个叶内最优规则 \(q(p)\) 变化快，常数 \(q\)
  分片需要很细的 \(p\)-空间划分。
- 本轮尝试：扩展法向量（随机有理向量、样本差分方向）、改进叶内采样与阈值细化、多轮
  增量细分、只保留高频互补和方向 \(p_0+p_7,p_1+p_6,p_2+p_5,p_3+p_4\) 的快速搜索。
  细分有效但收益递减：当前 925 叶精确叶界中位数约 \(0.22684\)，625 叶 \(>0.225\)，
  825 叶 \(>0.22\)，最坏叶仍约 \(0.23485\)。要压到 \(0.2178\) 需要把绝大多数叶再细分数层，
  按当前 7 维分片效率预计需要数千至上万叶；对应精确对偶证书生成/验证与 JSON 体积都显著增大。
- 仅用 64 个 \(\pm1\) 法向与 4 位小数阈值的旧搜索在约 530 叶处出现平台；加入 5 位小数阈值
  与更多互补和方向后有改善，但未改变量级。贪心逐叶切分不是达到 gap≤0.01 的高效方法。
- 探索过固定 \(p\) 点值 LP、最优 \(q(p)\) 的结构（在 \(p_0\) 附近最优 \(q\) 约为
  \(\big((\sqrt{10}-1)/3,\ (4-\sqrt{10})/6,\ (4-\sqrt{10})/6,\ 0\big)\)，且 \(p_0\) 处
  局部方向扰动下点值均下降）以及简单仿射规则拟合（全局拟合差，样本最坏约 0.338），
  均未形成可独立验证的闭式全局规则或半代数证书。**这些只作后续工作线索，不是定理。**

## 2. P2：审计标签版本（m 个 i.i.d. 样本）

冻结模型：规则看到精确 \(p\) 与 \(m\) 个 i.i.d. 样本 \((Y^t,V^t)\sim P\)（全评委+真值可见；
不允许自适应选评委混入主结论）；风险
\[
V_m^{\mathrm{rand}}(K,\mathrm{floor})
=\inf_{\text{rule}}\ \sup_{P\in\mathcal W_K}\mathbb E[\mathrm{regret}].
\]
样本可被规则忽略，故 \(V_m^{\mathrm{rand}}\le V_0^{\mathrm{rand}}\) 且随 \(m\) 单调不增。

### 2.1 小 \(m\)（m=0,1,2,3）

- \(m=0\) 退化为无标签全局问题：K=2 floor 精确 \(1/5\)（第一轮基线）；
  K=3 floor 等于 P1 的当前严格界 \([L_0,U_1]\)（未闭合，`bounded_improved_round3`）。
- \(m=1,2,3\)：对 K=2、K=3 floor 均 **未做**（not_done）。没有显式最优规则或下界对手证书，
  不写任何数值拟合或半成品结论；`results3.csv` 逐行标 `not_done`。

### 2.2 \(m\to\infty\) 衰减率（完整证明，非机器证书）

**定理（P2-rate）**：对所有 \(K\ge2\)、floor=3/5，存在绝对常数使
\[
\frac{6}{625\sqrt m}\ \le\ V_m^{\mathrm{rand}}(K,3/5)\ \le\ \frac{K+1}{\sqrt m},
\qquad m\ge1.
\]
从而 \(V_m^{\mathrm{rand}}(K,3/5)=\Theta(m^{-1/2})\)。常数不优化。

**上界（plug-in 经验准确率规则）**：对每个动作 \(a\in\mathcal A_K\)（共 \(K+1\) 个）及样本
\(s=(Y,V)\)，令 \(f_a(s)\in[0,1]\) 为动作 \(a\) 在样本上的正确指示（MAJ 在平票状态取 \(1/2\)，其余状态取 0 或 1；其余动作取 0/1 指示）。于是 \(\mathbb E f_a=\mathrm{acc}_a(P)\)。
规则以样本均值 \(\hat a_a=\frac1m\sum_{t=1}^m f_a(s^t)\) 作为各动作准确率估计，选
\(\hat a\in\arg\max_a\hat a_a\) 并确定性地执行该动作（规则满足冻结模型；亦可随机化平局）。
对任意 \(a\)，因 \(f_a\in[0,1]\) 有 \(\mathrm{Var}(f_a)\le1/4\)，由 Cauchy–Schwarz：
\[
\mathbb E|\hat a_a-\mathrm{acc}_a(P)|
\le \sqrt{\mathrm{Var}(f_a)/m}\le \frac{1}{2\sqrt m}.
\]
设 \(a^\ast\) 为真实最优动作，则
\[
\mathrm{acc}_{a^\ast}-\mathrm{acc}_{\hat a}
=(\mathrm{acc}_{a^\ast}-\hat a_{a^\ast})+(\hat a_{a^\ast}-\hat a_{\hat a})+(\hat a_{\hat a}-\mathrm{acc}_{\hat a})
\le 2\max_a|\hat a_a-\mathrm{acc}_a|.
\]
取期望并 union/sum 上界：
\[
\mathbb E[\mathrm{regret}]
\le 2\sum_{a}\mathbb E|\hat a_a-\mathrm{acc}_a|
\le 2\cdot (K+1)\cdot\frac{1}{2\sqrt m}
=\frac{K+1}{\sqrt m}.
\]
取上确界即得 \(V_m^{\mathrm{rand}}(K,3/5)\le (K+1)/\sqrt m\)。同样的证明适用于无 floor 类；
这里只声明 floor=3/5。

**下界（K=2 floor 的两点构造）**：取可观测联合投票分布
\[
p=(p_{00},p_{01},p_{10},p_{11})=\left(\frac14,\frac15,\frac15,\frac7{20}\right),
\qquad \sum p=1 .
\]
记 \(\delta_v=u_v-w_v\)，则 \(u=(p+\delta)/2,w=(p-\delta)/2\)，可行条件为
\(|\delta_v|\le p_v,\ \sum_v\delta_v=0,\ \langle\delta,\gamma_i\rangle\ge1/5\)（\(i=1,2\)）。
取基准
\[
\delta^0=\left(-\frac1{10},-\frac1{10},-\frac1{10},\frac3{10}\right).
\]
检查：\(\sum\delta^0=0\)，\(|\delta^0_v|\le p_v\)，且对两个评委
\(\langle\delta^0,\gamma_1\rangle=\langle\delta^0,\gamma_2\rangle=2/5\ge1/5\)
（准确率均 \(0.7>3/5\)），MAJ 准确率也为 \(0.7\)；三个动作在 \(P_0\) 处全部并列。
对任意 \(m\ge1\) 令
\[
\varepsilon=\frac{1}{100\sqrt m}\in(0,0.01],
\]
定义两个 world：
\[
\delta^{+}=\left(-\frac1{10},-\frac1{10}+\varepsilon,-\frac1{10}-\varepsilon,\frac3{10}\right),\quad
\delta^{-}=\left(-\frac1{10},-\frac1{10}-\varepsilon,-\frac1{10}+\varepsilon,\frac3{10}\right).
\]
二者与 \(P_0\) 共享同一 \(p\)，均满足 \(\sum\delta^\pm=0\)、\(|\delta^\pm_v|\le p_v\) 与
floor：两个评委准确率为 \(0.7\mp\varepsilon\ge0.69>3/5\)，MAJ 准确率恒为 \(0.7\)。
在两个 world 中，最佳动作分别为 \(J_2\) 与 \(J_1\)，最佳准确率为 \(0.7+\varepsilon\)，
MAJ 为 \(0.7\)。若任意随机规则在观测样本 \(s\) 后输出 \(q(s)=(q_M,q_1,q_2)\)，则
\[
R^+(s)=\varepsilon(q_M+2q_1),\qquad R^-(s)=\varepsilon(q_M+2q_2),
\]
且逐样本 \((q_M+2q_1)+(q_M+2q_2)=2(q_M+q_1+q_2)=2\)。记
\(P_+^{\otimes m},P_-^{\otimes m}\) 为两 world 的 \(m\) 样本分布，\(f(s)=q_M+2q_1\in[0,2]\)，
则
\[
\frac12\big(\mathbb E_+R^++\mathbb E_-R^-\big)
=\frac{\varepsilon}{2}\big(2+\mathbb E_+f-\mathbb E_-f\big)
\ge \varepsilon\big(1-\mathrm{TV}(P_+^{\otimes m},P_-^{\otimes m})\big),
\]
因为 \(|f|\le2\) 给出 \(|\mathbb E_+f-\mathbb E_-f|\le2\,\mathrm{TV}\)。
下面界定 TV。两 world 仅在状态 \(01,10\) 的条件标签概率不同，且
\[
\eta^\pm=\frac{p_v+\delta^\pm_v}{2p_v}=\frac14\pm\frac52\varepsilon ,
\quad \eta^+-\eta^-=5\varepsilon.
\]
其他两个状态条件概率相同。故单样本 KL（对称化后）为
\[
\mathrm{KL}(P_+\|P_-)
=\frac15\Big[\mathrm{KL}(\mathrm{Bern}(\eta^+)\|\mathrm{Bern}(\eta^-))
+\mathrm{KL}(\mathrm{Bern}(\eta^-)\|\mathrm{Bern}(\eta^+))\Big].
\]
当 \(\varepsilon\le0.01\) 时 \(\eta^\pm\in[0.225,0.275]\)，且对 \(\theta\) 在该区间有
\(\theta(1-\theta)\ge0.174375>1/6\)，由中值定理
\[
\mathrm{KL}(\eta^+\|\eta^-)+\mathrm{KL}(\eta^-\|\eta^+)
=(\eta^+-\eta^-)\big(\mathrm{logit}(\eta^+)-\mathrm{logit}(\eta^-)\big)
\le (5\varepsilon)^2/(1/6)=150\varepsilon^2,
\]
从而
\[
\mathrm{KL}(P_+\|P_-)\le 30\varepsilon^2,\qquad
\mathrm{KL}(P_+^{\otimes m}\|P_-^{\otimes m})\le30m\varepsilon^2.
\]
由 Pinsker 不等式
\[
\mathrm{TV}(P_+^{\otimes m},P_-^{\otimes m})
\le\sqrt{\frac{30m\varepsilon^2}{2}}
=\sqrt{15}\sqrt m\,\varepsilon
=\frac{\sqrt{15}}{100}<\frac4{100}=\frac1{25}<\frac12 .
\]
代回平均遗憾下界：
\[
\max\{\mathbb E_+R,\mathbb E_-R\}
\ge\frac12(\mathbb E_+R+\mathbb E_-R)
\ge \varepsilon\left(1-\frac{\sqrt{15}}{100}\right)
\ge \frac{1}{100\sqrt m}\cdot\frac{24}{25}
=\frac{6}{625\sqrt m}.
\]
因此 K=2 floor 的 \(V_m^{\mathrm{rand}}\ge6/(625\sqrt m)\)。

**K≥3 floor 的嵌入**：对任意 \(K\ge3\)，把 K=2 的状态扩展到 K 位，令第 \(3,\dots,K\) 位
恒等于第 1 位（即多余评委的票恒等于 \(J_1\)），并把上述 4 个状态的质量放到对应 K 位状态上
（其余状态质量 0）。在该支撑上，额外评委准确率等于 \(J_1\)（均 \(\ge0.69>3/5\)），
且 K 评委多数票在所有支撑状态上恒等于 \(J_1\) 的票，因此 MAJ 动作与 \(J_1\) 准确率相同；
样本分布中额外位由 \(V\) 确定，KL 与 K=2 完全相同。将上述 \(q_M+2q_1\) 换为低准确率组
总概率即可得到同一平均遗憾恒等式，故下界 \(6/(625\sqrt m)\) 对所有 \(K\ge2\) floor 成立。

**与 plug-in 规则的严格比较口径**：上述上界正是经验准确率 plug-in 规则（不利用精确 \(p\)
以外的额外结构）的严格非渐近界 \((K+1)/\sqrt m\)；下界给出同阶 \(6/(625\sqrt m)\)。
两者同阶，故 minimax 风险率为 \(\Theta(m^{-1/2})\)；常数远未匹配（例如 K=2 时上界
\(3/\sqrt m\)、下界 \(6/(625\sqrt m)\)，比值约 312.5）。本轮**没有**证明有限样本精确值，
也没有证明相位/阈值现象（qualitative 的“不可识别→可校准”过渡速率）；这些不写入结论。

## 3. P3：一般 K 随机化

### 3.1 K=4 floor 3/5 随机化（本轮收紧上界）

- 下界沿用第二轮 `adversary_rand` 精确证书：
  \[
  L_4=\frac{60831042919}{244527865000}\approx0.24876936998161744 .
  \]
- 新上界：常数随机规则
  \[
  q_4=\left(0,\frac14,\frac14,\frac14,\frac14\right)
  \]
  （不选 MAJ，四评委等权）。精确 LP 对偶证书给出对所有 \(b=0,\dots,4\)
  \[
  \max_b\sup_{P\in\mathcal W_4}\mathbb E[\mathrm{acc}_b-\mathrm{acc}_{q_4}]
  =\frac{3}{10}=0.3 .
  \]
  所有 5 个 \(b\) 的精确对偶乘子、等式 \(G^\top\lambda^{(b)}=c_b-\sum_a q_a c_a\) 与
  \(\lambda^{(b)}\cdot g\le 3/10\) 均在 `certificates3.json` 中并由 `verify_cert3.py` 逐项验证。
- 新区间 \([L_4,3/10]\)，上界从 \(2/5=0.4\) 降至 \(0.3\)，严格优于第二轮；仍 bounded
  （gap \(\approx0.05123\)），未闭合。

### 3.2 K=5 floor 3/5 随机化（本轮收紧上界）

- 下界沿用第二轮 `adversary_rand` 精确证书：
  \[
  L_5=\frac{475267307357}{2331950030000}\approx0.20380681457269476 .
  \]
- 新上界：常数随机规则
  \[
  q_5=\left(\frac3{23},\frac4{23},\frac4{23},\frac4{23},\frac4{23},\frac4{23}\right)
  \]
  （MAJ 权重 3/23，五评委各 4/23）。精确 LP 对偶证书给出
  \[
  \max_{b=0,\dots,5}\sup_{P\in\mathcal W_5}\mathbb E[\mathrm{acc}_b-\mathrm{acc}_{q_5}]
  =\frac{8}{23}\approx0.34782608695652173 .
  \]
  所有 6 个 \(b\) 的精确对偶乘子由 `verify_cert3.py` 逐项验证。
- 新区间 \([L_5,8/23]\)，上界从 \(2/5=0.4\) 降至约 \(0.34783\)，严格优于第二轮；仍 bounded
  （gap \(\approx0.14402\)），未闭合。

### 3.3 一般 K 随机化

本轮仅保留第二轮已证的确定性定理（所有 \(K\ge3\) 确定性全局值 \(=2/5\)）以及随机化平凡
界 \([1/5,2/5]\)；**没有**证明覆盖所有 \(K\) 的统一改进上界/公式，也没有证明 \(K\to\infty\)
极限。探索性浮点 LP 观察到常规则最优值 K=3 为 \(2/7\)、K=4 为 \(3/10\)、K=5 为 \(8/23\)、
K=6 为 \(1/3\)，但 K=6 未做精确证书，且这些有限 K 观察不构成一般 K 定理；在
`PAPER_SKETCH3.md` 中标为 open/conjecture，不当作新结果。`results3.csv` 明示一般 K
随机化行仍为 `baseline_trivial_no_new_result`。

## 4. P4：论文材料、撞车检查与 Lean

### 4.1 撞车检查记录（2026-12-16，UTC+8）

- 检索目标：arXiv:2612.11523 是否已有 v2/后续；是否已有工作闭合 K=3 floor 随机化全局值
  或做带审计标签的 minimax 理论。
- 直接抓取 `https://arxiv.org/abs/2612.11523`（2026-12-16 20:54 CST）：页面显示
  **仅 v1**，提交时间 2026-12-07 17:18:31 UTC，标题 *When Majority Vote Hurts: LLM-Judge
  Panels Can Trail a Single Judge under Frozen Evaluation Protocols*，作者 Zijia Wang,
  Linfeng He, Wenhao Hui, Haoran Liu, Yufei Luo，cs.MA，AAAI-27 Main Track，17 pages；
  无 v2/后续版本记录。
- 通用搜索（2026-12-16，关键词含标题、arXiv 号、randomized unlabeled judge selection
  minimax regret audit labels minimax 等，来源避开微博/知乎）未发现：已闭合 K=3 floor
  随机化全局值的工作，或同模型的审计标签 minimax 小 m 精确值/衰减率工作。命中的 HMT
  原文 Theorem 2 明确只针对同一 \(p\) 的两世界子博弈与 global commitment，给出
  det=1/10、rand=1/20（与第二轮 witness 一致），不覆盖 query-adaptive routing 或本轮的
  全局随机化紧界/审计标签率。
- 记录 URL：
  - `https://arxiv.org/abs/2612.11523`
  - `https://arxiv.org/html/2612.11523v1`

### 4.2 论文材料

`PAPER_SKETCH3.md` 已更新：将本轮已证（精确证书）、有界改进、猜想、未做分别标注；
新增 P2 渐近率定理与 plug-in 比较；写明与 arXiv:2612.11523 的差异（我们的 K=3 全局
随机化界、K=4/5 收紧、审计标签 minimax 率、与 06/11 “Price of Audit Labels”的连接）。
P2 的 k=3 m=0 引用 P1 界；P2 小 m 与自适应查询变体标未做。

### 4.3 Lean

Lean 形式化（可选）本轮 **未做**；没有声称完成或提交任何 `sorry` 文件。

## 5. 结论汇总

| 条目 | L（精确/证书） | U（精确/证书） | exact | 状态 |
|---|---|---|---|---|
| K=3 floor rand（P1） | \((22-4\sqrt{10})/45\approx0.2077975413\)（qsqrt10 证书 + 有理 aux） | \(146784001/625000000=0.2348544016\)（925 叶树 + 逐叶精确对偶） | false | bounded_improved_round3，gap≈0.027057 |
| K=4 floor rand（P3） | \(60831042919/244527865000\approx0.2487693700\)（沿用二轮证书） | \(3/10\)（常规则 q=(0,1/4×4)+精确对偶） | false | bounded_improved_round3 |
| K=5 floor rand（P3） | \(475267307357/2331950030000\approx0.2038068146\)（沿用二轮证书） | \(8/23\approx0.3478260870\)（常规则 q=(3/23,4/23×5)+精确对偶） | false | bounded_improved_round3 |
| P2 小 m | m=0: K2 精确 1/5；K3=P1 界 | 同左 | false | m=1,2,3 not_done |
| P2 渐近率 | \(6/(625\sqrt m)\)（完整证明） | \((K+1)/\sqrt m\)（plug-in 证明） | — | proved_asymptotic（非机器证书） |

**失败/未达项如实声明**：P1 未闭合且未达到 gap≤0.01；P2 小 m 精确值/严格界未做，
自适应查询变体未做；P3 一般 K 随机化统一上界/公式未证明；P4 Lean 未做；P2 渐近常数
未优化。所有已认证上界/下界均由 `verify_cert3.py` 通过，定义与第二轮基线未改动。