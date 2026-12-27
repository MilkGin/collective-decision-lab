# 方向 A「反转预算」自动科研循环 · 第 2 轮报告（2026-12-26）

2026-12-26 · 探索性数值实验，待外部复核 · 表头字段（方向 / 账号 / 短名 / 基线 / 前作）见 `REPORT.md` 顶部 · 全部产物在本实验目录 · 只用 Python 3.12 标准库（`fractions.Fraction` 精确判号）。

> 本报告取代 `REPORT.md` §3.3 的旧上界猜想（`Θ(log k / log log k)` 已被下面 §2 的反例族推翻）。

## 0. 结论先行（一屏）

1. **原猜想 `r(k)=Θ(log k/log log k)` 被推翻。** 实分圆平移族 `P_n(L)=(L−1)²·M_n(3−L)`（`M_n` = `2cos(2πk/n)`（gcd(k,n)=1, k≤n/2）的极小多项式）满足 `sw1(P_n)=φ(n)/2=m`、`cost(P_n)≈4.2^m`：n=71（m=35）时 cost=6.266e21、`cost^{1/m}=4.195`，且比值随 m 单调下降（m=2 → 10.58）。**新下界：`r(k) ≥ 0.69·ln k`（ln k/1.44）**，比 `ln k/ln ln k` 陡得多。
2. **下界是「实时可图」的，不只是 cost 口径。** 全部 32 个 n（5..71）的强制度序列在两边都通过 Erdős–Gallai（压缩计频 O(D²)），T=0，`k=cost/4` 为整数：`r(28)≥2, r(98)≥3, r(125)≥3, r(325)≥4, r(2312)≥5, r(5689)≥6, r(9694)≥6, r(164701)≥8, …, r(1566517903770938973677)≥35`（n=71）。
3. **新候选 `r(k)=Θ(log k)`，但上界 `O(log k)` 未证。** 目前能严格化的最强上界仍只是线性 `sw1 ≤ cost ≤ 4k`。三条工具路线（Mahler、判别式、Descartes）都到不了指数下界，缺一条核心引理 **G1**：「`P∈Z[L]`、`(L−1)²|P`、有 m 个互异根 >1 ⇒ `cost(P) ≥ c^m`」。
4. **枚举 `R(k)`（放松可图性上界）**：k≤10 与真值 r(k) 一致；**k=11 的 R=2 是伪值**（可图性 gap，见 §3.2）；**k=12：R(12)=2 → r(12)=2 首次上台阶**；**k=13：R(13)=2 完整枚举（482 s）→ r(13)=2 精确**；**k=14 完成 99.89%（3,045,994 / 3,049,332），未证伪 R=2，剩 3,338 个叶子未认证**；k=15/16（C=60/64：6.36M / 12.95M 个 signed 多项式）未跑。
5. **两处反例/障碍**：(a) 上界启发式「ℓ1(f) ≥ 2^m」是错的——`f(x)=x⁵−2x⁴+2x−1=(x−1)(x⁴−x³−x²−x+1)`，ℓ1=6，3 个互异正根 0.581、1、1.722；(b) 文献里「系数有界 ⇒ 实零点数」的标准上界是 `c√n`（区间还在 [−1,1]），既借不到 `O(log C)`，还提示真增长可能更大（`C^ε`），`Θ(log C)` 未必真。
6. **需用户拍板的岔口**见 §6（上界路线 / 计算预算 / 是否入仓或开 PR / 是否转 B/C/D）。

---

## 1. 口径（不变）

- `P(L)=Q_B−Q_A=Σ_{d≥0}c_d L^d`，`c_d=n_B(d)−n_A(d)`（d≥1），`c_0=−Σ_{d≥1}c_d` 自动使 `P(1)=0`；**唯一约束 `Σ_{d≥1} d·c_d=0`**（`P′(1)=0`）。
- `cost(P)=Σ_{d≥1} d|c_d|`，`(L−1)²|P`。
- `sw1(P)` = P 在 `(1,∞)` 的奇重实根个数（精确有理 Sturm 链，`r_k_enum.py` 的 `sign_changes_above_one`）。
- `r(k)` = 可图 pair 的真最大值；`R(k)` = 放松可图性（只留 cost≤4k）的最大值；`r(k) ≤ R(k)`，`r(k)` 单调不减（两图同加一个 K2 分量不改变 P）。
- 成本恒等式（上一轮）：`k = cost(P)/4`（可图时，T=0），否则 `k = cost/4 + T/2`（两边各加 T 个叶子）；任意 k 边实现必有 `cost ≤ 4k`。

---

## 2. 反例族与新下界（推翻 Θ(log C/log log C)）

族：`M_n(x)` = `2cos(2πk/n)`（gcd(k,n)=1, k≤n/2）的极小多项式（次数 `m=φ(n)/2`，monic ∈ Z[x]）；`u_n(L)=M_n(3−L)`（根 `3−2cos(2πk/n) ∈ (1,5)`，互异单根）；`P_n(L)=(L−1)²u_n(L) ∈ Z[L]`。

| 对比项 | 实分圆平移族 | 自然族 `(L−1)²∏(L−j)` |
|---|---|---|
| 变号数 m | `φ(n)/2` | m |
| cost | 实测 `≈ e^{2.07}·e^{1.379 m}`，`cost^{1/m}` 递减至 **4.195**（m=35） | 16,76,428,2808,21096（≈ 6.5^m–7^m） |
| 下界 | `r(k) ≥ ln k / 1.44 ≈ 0.69 ln k` | `r(k) ≥ ln k / ~1.9`（弱） |

关键数据（`upper-bound\cyclo_family.csv`, 32 行）：

| n | m=φ(n)/2 | sw1 | cost | cost^{1/m} | k=cost/4 | 可图(T=0) |
|---|---|---|---|---|---|---|
| 5 | 2 | 2 | 112 | 10.583 | 28 | ✓ |
| 7 | 3 | 3 | 500 | 7.937 | 125 | ✓ |
| 9 | 3 | 3 | 392 | 7.319 | 98 | ✓ |
| 11 | 5 | 5 | 9,248 | 6.212 | 2,312 | ✓ |
| 13 | 6 | 6 | 38,776 | 5.818 | 9,694 | ✓ |
| 15 | 4 | 4 | 1,300 | 6.005 | 325 | ✓ |
| 17 | 8 | 8 | 658,804 | 5.338 | 164,701 | ✓（本轮补 EG） |
| 23 | 11 | 11 | 43,502,180 | 4.948 | 10,875,545 | ✓ |
| 31 | 15 | 15 | 10,833,624,284 | 4.666 | 2.71e9 | ✓ |
| 41 | 20 | 20 | 10,010,480,059,228 | 4.467 | 2.50e12 | ✓ |
| 53 | 26 | 26 | 34,074,434,508,835,360 | 4.324 | 8.52e15 | ✓ |
| 61 | 30 | 30 | 7.52e18 | 4.258 | 1.88e18 | ✓ |
| 71 | 35 | 35 | 6,266,071,615,083,755,894,708 | 4.195 | 1.5665e21 | ✓ |

- 「可图」= 强制度序列 `a_d=max(−c_d,0)`（A）与 `b_d=max(c_d,0)`（B）双方通过 Erdős–Gallai（按频次压缩、只看块边界 k，Tripathi–Vijay），`cyclo_graphical.csv`。**n=5..71 全 32 个全 True**（子代理之前只验到 n≤21，其余标 unchecked）。→ 下界在原图模型直接成立。
- `cost` 恒为 4 的倍数 → `k=cost/4` 为整数。
- 对照：未平移实分圆 `M_p(L)`（根 `2cos(2πk/p)∈(1,2)` 约 p/6 个）p=97 → m=16，cost≈5.7e11，`cost^{1/m}=5.43`（常数更差）。
- 结论：`r(k) ≥ 0.69 ln k`（**新下界，已可图实现**）；原 `Θ(log k/log log k)` 作上界被推翻。

---

## 3. 枚举：r(k) 与 R(k)

### 3.1 总表（k=1..14）

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **r(k)**（真值） | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | **2** | **2** | ≥2 |
| **R(k)**（放松） | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | **2(伪)** | 2 | 2 | 2（暂定*） |
| 状态 | \multicolumn{13}{c}{} k≤12 由度序列 pair 穷举；k=12,13 由 cost 空间完整枚举；k=14 见下 |

- k≤12：`r(k)` 由度序列 pair 精确穷举（`r_k_valid.json`，k=12 共 184,528 对，耗时全程 392.5 s）；k≤8 经独立复算一致（`independent-verify\w5-verify.md`）。
- k=13：`R(13)=2` 完整枚举（C=52，1,428,634 个 signed 多项式，482.1 s），V 分布 `V=0: 1,293,118; V=1: 131,848; V=2: 1,074`，无 V>2 → 无 sw1≥3 → `R(13)≤2`；又 r 单调 + r(12)=2 → **r(13)=2 精确**。
- k=14：*C=56 枚举跑到 3,045,994 / 3,049,332（**99.89%**）时被 1140 s 墙钟截断；V 分布 `0: 2,751,466; 1: 291,806; 2: 2,722`，**没有 V≥3 → 未出现 sw1≥3 候选**；剩 3,338 个叶子未认证。故 R(14)=2 是暂定值，不能当证明。

### 3.2 k=11 的 gap：是口径差，不是真差异

- 见证 `P=[4,−8,3,0,2,0,0,−2,1]`（`L⁸−2L⁷+2L⁴+3L²−8L+4`），cost=44，sw1=2（根 1.2056、1.3532 >1）。
- 强制度序列 `A=[8,4,4,2,2,2]`、`B=[7,7,1^8]`，Erdős–Gallai 两边在 T=0 均**不可图**。
- 两边各加 `T=4` 个叶子后可图 → `k = 44/4 + 4/2 = 13` ⇒ `r(13) ≥ 2`（与 r(12)=2 一致）。结论：`R(11)=2 > r(11)=1` 纯属「放松可图性」伪值，r(11)=1 正确；此例同时说明 **cost 约束 ≡ 可图性 gap 最多 1 档**（k=11 伪、k=13 落地）。

### 3.3 方法与自检

- `enum-cost\enum_cost.py`：DFS 按 d 递增填 `c_d`，状态 `(d, s1=Σd·c_d, spent)`，剪枝 `|s1|>C−spent`；Descartes 快筛 `V(1)=#变号(P(1+t) 的系数)`；仅 `V>best` 才跑有理 Sturm；`P↦−P` 规范化。
- 计数对照（独立 DP `upper-bound\dp_count.py`）：C=8/16/24/32/40/48/52/56/60/64 → 18 / 290 / 2,868 / 20,782 / 125,174 / 655,386 / 1,428,634 / 3,049,332 / 6,355,526 / 12,949,090（signed，非零）。
- 交叉核对：`crosscheck_subset.json`，k≤8 的 6084 个 pair 多项式对约束/成本/Sturm 全部 0 问题。
- 注意：两个子代理在 C=40..64 出现汇报口径重叠（upper-bound 只跑 C≤40 完整；enum-cost 覆盖到 C=52 完整，以 enum-cost 为准）。

---

## 4. 上界引理：试过的工具与缺口

### 4.1 已证（严格）

| 编号 | 内容 |
|---|---|
| L1 | `deg P ≤ cost(P) ≤ C`；`sw1 ≤ deg P ≤ C` |
| L2 | `#supp(P) ≤ cost(P)`；Descartes（`S(t)=P(1+t)`）⇒ `sw1 ≤ V(1) ≤ #supp ≤ C` |
| L3 | Cauchy 根界 `|α| ≤ 1+max|c_d/c_D| ≤ C+1` |
| L4 | 平移族下界 `max sw1 ≥ log_{4.2} C`（可图实现，§2） |

### 4.2 五条工具逐条判定（`upper-bound\tool_assessment.py/json`）

| 工具 | 结论 |
|---|---|
| (i) `ℓ1 ≥ 2^m` 启发式 | **假**（本轮反例：`x⁵−2x⁴+2x−1`，ℓ1=6，3 正根；子代理只穷举了 ℓ1≤10, deg≤4 没覆盖到） |
| (ii) Mahler 测度 / 根积 | 只给 `∏s_i ≤ M(H) ≤ cost`（方向反）；根贴 1 时 `∏s_i≈1+Σε` 失效 |
| (iii) 判别式 / 根分离 | 可证（`|disc|≥1`，`≤D^D M^{2D−2}`，`sep≥√3|disc|/(D^{D/2+1}M^{D−1})`），但量级太弱，推不到 sub-polynomial |
| (iv) 二项式变换 `Q(t)=P(1+t)/t²∈Z[t]` | 高度被放大，只把问题换成 Q 的系数/变号（仍受 Descartes 控制） |
| (v) Descartes / `V(1)` | 唯一能落地的，但只给线性界 `sw1≤V(1)≤#supp≤C` |

### 4.3 缺口（要证 O(log C) 缺哪条引理）

- **G1（核心）**：`P∈Z[L]`，`(L−1)²|P`，有 m 个互异根 >1 ⇒ `cost(P) ≥ c^m`（某 c>1）。目前三条工具都到不了。
- **G2（可约性）**：P 可约时根分属不同因子，trace/测度型定理（Schur–Siegel–Smyth、Dobrowolski、Borwein–Erdélyi–Kós）不能跨因子合并；需要直接对「加权 ℓ1 + 多根」的组合引理。
- **G3（中间目标）**：先证 `V(1) ≤ O(log C)` 则 `sw1 ≤ O(log C)`。`V(1)` 是 `b_j=Σ_{d≥j+2}c_d·binom(d,j+2)` 的变号数。对照族 `W_m(t)=Σ_{k=0}^m(−1)^k t^k`：`V(1)=m` 而 cost≈`2.2^m`（m=1..8：16,48,128,320,768,1792,4096,9216），sw1 只有 0/1；在 C≤52 枚举样本里 V 只取 {0,1,2}。→ 「V(1) 的 O(log C)」看起来比 sw1 好证，但未证。

### 4.4 文献（真实 URL，均不直接覆盖本条件）

1. Erdélyi, "The number of real zeros of polynomials with constrained coefficients", arXiv:2409.09553 — `|a_0|=1,|a_j|≤M` 的 p 在 `[−1,1]` 上零点 `≤ c n^{1/2}(1+log M)^{1/2}`。https://arxiv.org/pdf/2409.09553v4
2. Borwein–Erdélyi–Kós, "Littlewood-type problems on [0,1]", PLMS — `|a_j|≤1` 多项式在 `[−1,1]` 实零点 `≤ c√n`（本质最优）。https://www2.math.tamu.edu/~terdelyi/papers-online/PLMS.pdf
3. Borwein, "Questions about polynomials with {0,−1,+1} coefficients" — Problem 4：0/1 系数多项式实零点是否 `≤ c log n` 仍开放。http://www.cecm.sfu.ca/~pborwein/PAPERS/P127.pdf
4. 根分离综述 — arXiv:1907.01232。https://arxiv.org/html/1907.01232v2
5. Dobrowolski 下界综述 — http://core.ac.uk/download/pdf/28961628.pdf
6. Schur–Siegel–Smyth trace problem — https://arxiv.org/html/2609.29298
7. Borwein–Erdélyi, "The Integer Chebyshev Problem" — https://people.tamu.edu/~terdelyi/papers-online/ICP.pdf

Gap：这些上界的区间都是 `[−1,1]`（单位圆盘内）、系数上界是 M（不是加权 ℓ1），我们的根在 `(1,∞)` 圆盘外，条件不同、直接借不到；而且 `√n` 型上界反而提示我们的真增长可能大于 `log C`（如 `C^{1/4}`），`Θ(log C)` 未必真。

---

## 5. 障碍 / 反例汇总

1. **原猜想被推翻**：实分圆平移族（§2），`cost ~ 4.2^m`，下界 `r(k) ≥ 0.69 ln k`。
2. **ℓ1≥2^m 假**：`f(x)=x⁵−2x⁴+2x−1`，ℓ1=6，3 个互异正根 0.581/1/1.722。
3. **R(11)=2 是伪值**：`P=[4,−8,3,0,2,0,0,−2,1]`，cost=44，可图性 gap（T=4 → k=13）。
4. **枚举速度**：DFS 内部节点 ≫ 叶子（C=32：436 万节点 / 2.08 万叶子）；C=56 需 ~1140 s 才到 99.89%；C=60/64 纯 Python 跑不完（估计数小时～十几小时）。
5. **上界缺口**：G1 无工具可用；`Θ(log C)` 本身未必真。

---

## 6. 需用户拍板的岔口

| # | 岔口 | 选项（默认建议） |
|---|---|---|
| 1 | 上界路线 | (a) 主攻 G1（`cost ≥ c^m`）：找「m 个根 ⇒ 判别式/系数下界」的组合证法（风险高）；(b) 先攻中间目标 `V(1)≤O(log C)`（可能更容易，但只给 sw1 上界、不闭环）；(c) 不再追全定理，只把「反例族 + 新下界 + 枚举」整理成 short note（**建议**，最稳）；(d) 先找更便宜族（测试是否 C^ε 型）来判定 1； |
| 2 | 计算预算 | (a) 停（**建议**）：k≤13 已完整、k=14 99.89% 够用；(b) 补跑 k=14 剩下 3,338 个叶子（约 1 分钟内？按比例 ~1 s 级）；(c) 重写 C 扩展/位运算剪枝跑 k=15,16（C=60/64：6.36M / 12.95M，估数小时）；(d) 再跑 k=17+（C≥68，0.26 亿起，不建议） |
| 3 | 入仓 / PR | (a) 保持只读、不写论文仓库（**当前约束**）；(b) 允许把本轮 note 写进你的 fork 或开 draft PR（需你书面允许） |
| 4 | 是否转方向 | (a) 继续方向 A（下轮：G1 或 V(1)）；(b) 转 B/C/D（superagent-vote 评分 B 34.01 接近 A 34.34）；(c) 暂停 |

---

## 7. 文件清单与复算命令

目录：本实验目录（完整清单与命令表见 `README.md`）。

| 文件 | 内容 |
|---|---|
| `REPORT.md` | 上一轮（一周门 + 引理 3 推广）；§3.3 旧猜想已被本报告推翻 |
| `REPORT-round2.md` | **本报告** |
| `check_cyclo_family.py` | 平移族 cost/sw1（主控，仅打印不落盘） |
| `cyclo_graphical.py` / `cyclo_graphical.csv` | **本轮新增**：压缩 EG 可图性验证，n=5..71 全 True（T=0） |
| `r_k_valid.json` / `r_k_enum.py` 等 | k≤12 度序列 pair 穷举（r(k) 真值表） |
| `upper-bound\upper_bound_notes.md` | 上界引理严格化/反例/工具/文献（子代理 1） |
| `upper-bound\cyclo_family.csv/json`、`cyclo_family.py` | 平移族 n=5..71，32 行 |
| `upper-bound\dp_count.py`、`enum_count.csv`、`enum_count_exact.json` | DP 精确计数 |
| `upper-bound\enum_search.py/csv/json`、`wm_family.py/json`、`tool_assessment.py/json`、`make_table.py` | C≤40 穷举、V(1) 对照族、五路线评估 |
| `enum-cost\enum_cost.py` | cost 空间 DFS 枚举 + Descartes 筛 + Sturm + EG |
| `enum-cost\compare_valid.csv/json` | k≤12 的 R vs r、gap 案例 |
| `enum-cost\enum_results.csv/json`、`enum_k13_16_report.md` | k=13（完整）、k=14（99.89%） |
| `enum-cost\crosscheck_subset.json` | 6084 项交叉核对，0 问题 |
| `independent-verify\w5-verify.md` | 独立复算 k≤8（前几轮） |

复算命令（Python 3.12，标准库）：

```powershell
python cyclo_graphical.py            # 可图性全表 n=5..71 -> cyclo_graphical.csv
python upper-bound\cyclo_family.py   # 平移族 cost/sw1 -> upper-bound\cyclo_family.csv
python upper-bound\dp_count.py       # DP 计数
cd enum-cost
python enum_cost.py --selftest
python enum_cost.py --compare --kmax 12
python enum_cost.py --run 13,14 --time-budget 900
```