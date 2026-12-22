# Lean 4 证明范围

[报告](../REPORT.md) · [前作 Theorem B 材料](../../unlabeled-judge-minimax/PAPER_SKETCH.md)

固定 Lean 4.8.0 与 mathlib v4.8.0。安装 elan 和 Git 后，在本目录运行（首次下载依赖和 mathlib 缓存需要网络）：

~~~sh
cd ideas/06/experiments/MilkGin/lean-theorem-b/lean
lake update
lake exe cache get
lake build
lake env python -B verify.py
~~~

`lake build` 通过 `lakefile.lean` 的 `lean_lib TheoremB`（roots `Core, Upper, Lower, Main`）构建四个模块。[verify.py](verify.py) 在临时目录中从头编译四个模块，再用 `#print axioms` 审核下表中 12 个结论的传递依赖；拒绝编译警告、错误、占位符 `sorry` 和标准公理集合 `{propext, Classical.choice, Quot.sound}` 以外的公理。

| 文件 | 复核结论 | 作用 |
|---|---|---|
| [Core.lean](Core.lean) | — | `World`、动作 `MAJ/J1/J2`、准确率 `acc`、可行世界类 `IsWorld`（K=2，floor=3/5） |
| [Upper.lean](Upper.lean) | `ytie_regret_le` | 单样本规则 `Ytie` 在任意可行世界上 regret ≤ 3/25（t-参数恒等式与 |t| ≤ 2/5） |
| [Lower.lean](Lower.lean) | `lower_bound`, `lower_bound_prior`, `P1_isWorld`, `P2_isWorld`, `P1_prior`, `P2_prior` | 两个共享票先验 `prior0 = (3/10,1/5,1/5,3/10)` 的可行世界 `P1`、`P2`：任意随机化单样本规则的 max(regret_P1, regret_P2) ≥ 3/25；对读票先验 `p = u + w` 的规则同样成立 |
| [Main.lean](Main.lean) | `theoremB`, `theoremB_value`, `theoremB_prior`, `lower_bound_attained`, `P1_P2_same_prior` | 汇总：上界 + 下界 ⇒ minimax 值恰为 3/25 |

**结论**　K=2、floor=3/5、一个全观测样本 `(Y,V)` 的审计标签设置下，随机化单样本规则的极小极大 regret 精确等于 `3/25`（前作 `unlabeled-judge-minimax` 的 Theorem B，机器证书在 `rounds/round5_output/verify_cert5.py`）。

**边界**　仅形式化 Theorem B 的 minimax 值及其上下界。前作其余结论（Theorem A/C/D、一般 K、无标签 K=4 等）没有形式化；`IsWorld` 按 `Core.lean` 中的定义固定 K=2，不覆盖其他 K 或 m。上界只需证确定性规则 `Ytie`（minimax 上界只需展示一条好规则）；下界覆盖 `IsRule` 的随机化规则以及 `IsPriorRule` 的读先验规则。

**负对照**　在临时副本中做两处改动，Lean 均拒绝（2026-12-22 实跑）：(1) 把 `Upper.lean` 的 `ytie_regret_le` 结论由 `3/25` 改成 `3/24`，`upper_alg` 的结论 `≤ 3/25` 与 `≤ 3/24` 类型不匹配而编译失败；(2) 把 `Lower.lean` 的 `lower_bound` 结论由 `3/25` 改成 `5/25`，最终 `linarith` 失败而编译失败。仓库保留正确版本。
