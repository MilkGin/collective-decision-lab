# [06] Lean 4 形式化 Theorem B：K=2、floor=3/5、m=1 审计标签的 minimax 值 3/25

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 06 / MilkGin / lean-theorem-b |
| 类型和进度 | 理论（机器检验的形式化证明）。完成：Theorem B 的上界、下界与精确值均在 Lean 4.8.0 + mathlib v4.8.0 中编译通过，无 `sorry`，仅依赖标准公理 |
| 关联任务 | 承接 `unlabeled-judge-minimax` 的 Theorem B（`PAPER_SKETCH.md`），把此前仅由 Python 证书验证的代数与有限枚举证明写成 Lean 4 定理 |
| 基线版本 | `5b84eb771183c176c5479392019ec29b0bc8ecdd`（origin/main，2026-12-21） |
| builds_on | `ideas/06/experiments/MilkGin/unlabeled-judge-minimax/`（Theorem B 与 `rounds/round5_output/verify_cert5.py` 中的 `verify_sample_rule_universal_bound` / `verify_finite_world_bayesian_lower`） |
| 工具与分工 | 豆包（Lean 证明 `Core/Upper/Lower/Main`、`verify.py` 与 README）；MilkGin 验收。Lean 4.8.0（elan），mathlib v4.8.0，lake 依赖固定于 `lean-manifest.json` |

## 假设与判据

- 冻结定义沿用前作 `unlabeled-judge-minimax`：K=2 个二元评委，状态 v=0,1,2,3 对应票 `00,01,10,11`；world 为 `u_v=P(Y=1,V=v)`、`w_v=P(Y=0,V=v)`；动作 `MAJ`（平票公平硬币）、`J1`、`J2`；`acc_a = Σ_v [u_v s_a(v) + w_v(1−s_a(v))]`。主类 `W_K`（`Core.lean` 的 `IsWorld`）：u,w ≥ 0，`Σu=Σw=1/2`，两位评委准确率 ≥ 3/5。
- 审计标签设置 m=1：规则看见一个全观测样本 `(Y,V)` 后输出动作（或动作分布）。风险为 `inf_rule sup_{P∈W_K} E[regret]`，其中 `regret = max_a acc_a − E[acc_{rule}]`。
- 主张（Theorem B）：该极小极大值精确等于 `3/25`。可推翻条件：任一 Lean 定理编译失败、出现 `sorry` 或 `#print axioms` 列出 `{propext, Classical.choice, Quot.sound}` 以外的公理；或 `IsWorld`、`s`、`ytie`、`IsRule` 的定义与前作冻结定义不一致。
- 形式化范围只覆盖 Theorem B 本身，不覆盖前作其余定理（A/C/D、一般 K、无标签 K=4 等）。

## 方法与复算

从仓库根目录执行（首次 `lake update` / `lake exe cache get` 需网络下载 mathlib v4.8.0 及 olean 缓存）：

~~~sh
cd ideas/06/experiments/MilkGin/lean-theorem-b/lean
lake update
lake exe cache get
lake env python -B verify.py
~~~

`verify.py`（仿 `study/diffusion13/extrema/lean/verify.py`）在临时目录中依次把 `Core.lean`、`Upper.lean`、`Lower.lean`、`Main.lean` 从零编译为 olean，任何 error/warning/`sorry` 都判失败；随后用 `#print axioms` 审核 8 个结论的公理依赖。实际运行环境：macOS x86_64，elan 安装的 Lean v4.8.0，mathlib v4.8.0 缓存，2026-12-22 全部通过（每模块仅依赖 `propext, Classical.choice, Quot.sound`）。

证明结构：

| 文件 | 主要结论 | 证明要点 |
|---|---|---|
| `Core.lean` | 定义 | `Action = MAJ/J1/J2`，`s` 的动作真值表，`World`，`acc`，`IsWorld` |
| `Upper.lean` | `ytie_regret_le : IsWorld P → regret P ytie ≤ 3/25` | 展开得 `acc_MAJ/J1/J2` 与 `expAcc_ytie_eq`；令 `t=(u2+w1)−(u1+w2)`，用 `A0+A1+A2=1`、`j1=m+t/2`、`j2=m−t/2` 得 `expAcc = m + t²/2`；由恒等式 `2/5−t=(j2−3/5)+A2+(u0+w3)` 与 `2/5+t=(j1−3/5)+A1+(u0+w3)` 得 `|t|≤2/5`；故 regret `= (|t|−t²)/2 ≤ 3/25` |
| `Lower.lean` | `lower_bound : IsRule r → 3/25 ≤ max (regretR P1 r) (regretR P2 r)` | `P1: u=(0,0,1/5,3/10), w=(3/10,1/5,0,0)`；`P2: u=(0,1/5,0,3/10), w=(3/10,0,1/5,0)`，共享先验 `(3/10,1/5,1/5,3/10)`；`P1/P2` 均证 `IsWorld`，`bestAcc=1`。对 8 个样本结果分别给出组合贡献 `C(y,v,a)=½(P1_mass·acc1+P2_mass·acc2)` 的上界（0, 1/10, 1/10, 6/25, 6/25, 1/10, 1/10, 0，和为 22/25），对任意随机化分布 `r` 用加权平均得 `½E1+½E2 ≤ 22/25`，从而 `½regret1+½regret2 ≥ 3/25` |
| `Main.lean` | `theoremB`, `theoremB_value`, `lower_bound_attained`, `P1_P2_same_prior` | 合取上界 `ytie_regret_le` 与下界 `lower_bound`；推论：minimax 值 = 3/25，且下界总由一个 `P1`/`P2` 实现 |

## 结果与差异

| 项 | 前作（Python 证书） | 本次（Lean 4） | 判定 |
|---|---|---|---|
| 上界（Ytie 规则） | `verify_cert5.py` 在 6 个自由变量多项式环中逐项核验恒等式 | `ytie_regret_le`：对任意满足 `IsWorld` 的 world 形式证明 regret ≤ 3/25 | 一致 |
| 下界（两 world） | 枚举 8 个单样本结果精确计算 Bayes 风险 3/25 | `lower_bound`：对任意 `IsRule`（随机化）证明 max(regret_P1, regret_P2) ≥ 3/25 | 一致（且 Lean 版覆盖随机化规则） |
| 精确值 | Theorem B：`L=U=3/25` | `theoremB_value`：minimax 值 = 3/25 | 一致 |
| 公理依赖 | — | 8 个结论均只依赖 `[propext, Classical.choice, Quot.sound]`；无 `sorry`、无警告 | 通过 |

运行 `lake env python -B verify.py` 正常输出：版本号、4 行 `Checked <模块>`，以及 8 行 `'JudgeMinimax.<名字>' depends on axioms: [propext, Classical.choice, Quot.sound]`。

## 失败尝试与边界

- 仅形式化 Theorem B。前作其余结果（Theorem A/C/D、K=4 精确闭合、一般 K 的 2/5、`m→∞` 速率等）仍是 `not_done`（Lean 意义下），本实验未触及。
- `IsWorld` 固定 K=2；`MAJ` 平票公平硬币按 `s` 表中的 1/2 直接编码，不另建随机化动作模型。
- 上界只证明了确定性规则 `Ytie`；对一般随机化规则的上界依赖“任何规则都可视为 `Ytie` 的混合”这一观察（或直接在 `expAccR` 上做同样代数），本次未在 Lean 中写出随机化版本的上界，但 `lower_bound` 已对随机化规则成立。
- 实现期间踩过的坑：`Core.lean` 初版 `import Mathlib` 并在 `ℝ` 值定义上未标 `noncomputable` 导致编译失败（已改为最小 import + `noncomputable section`）；`deriving Fintype` 在精简 import 下无 handler（`Action` 不需要 Fintype，已删）；本机内存 8GB、mathlib 编译较慢，单模块编译约 20–110 秒。
- 本实验不改共享文件；`ideas/06/README.md` 与首页索引请维护者另行更新。

## 交接

- 复核者最优先检查：(1) `Core.lean` 的 `s` 真值表与 `IsWorld` 是否与前作冻结定义逐项一致；(2) `Upper.lean` 的 `ytie` 动作表与前作 `[0,2,1,0,0,1,2,0]` 一致；(3) `Lower.lean` 的 `P1/P2` 数值与 `C` 表逐项一致；(4) 重跑 `lake env python -B verify.py` 得到 8 条公理依赖且无警告。
- 下一项有价值的检验：把上界也扩到随机化规则（`expAccR` 版的代数上界），或在同一 Lean 工程中补 Theorem C 下界与 `m→∞` 速率定理（`6/(625√m) ≤ V_m ≤ (K+1)/√m` 的常数部分）。
- 本实验未开 PR（按 MilkGin 当前授权：只推 fork 分支）。