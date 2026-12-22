# Lean 4 证明范围

[报告](../REPORT.md) · [前作 Theorem B 材料](../../unlabeled-judge-minimax/PAPER_SKETCH.md)

固定 Lean 4.8.0 与 mathlib v4.8.0。安装 elan 和 Git 后，在本目录运行（首次下载依赖和 mathlib 缓存需要网络）：

~~~sh
cd ideas/06/experiments/MilkGin/lean-theorem-b/lean
lake update
lake exe cache get
lake env python -B verify.py
~~~

[verify.py](verify.py) 在临时目录中从头编译四个模块，再用 `#print axioms` 审核下表中 8 个结论的传递依赖；拒绝编译警告、错误、占位符 `sorry` 和标准公理集合 `{propext, Classical.choice, Quot.sound}` 以外的公理。

| 文件 | 复核结论 | 作用 |
|---|---|---|
| [Core.lean](Core.lean) | — | `World`、动作 `MAJ/J1/J2`、准确率 `acc`、可行世界类 `IsWorld`（K=2，floor=3/5） |
| [Upper.lean](Upper.lean) | `ytie_regret_le` | 单样本规则 `Ytie` 在任意可行世界上 regret ≤ 3/25（t-参数恒等式与 |t| ≤ 2/5） |
| [Lower.lean](Lower.lean) | `lower_bound`, `P1_isWorld`, `P2_isWorld` | 两个共享票先验的可行世界 `P1`、`P2`：任意随机化单样本规则的 max(regret_P1, regret_P2) ≥ 3/25 |
| [Main.lean](Main.lean) | `theoremB`, `theoremB_value`, `lower_bound_attained`, `P1_P2_same_prior` | 汇总：上界 + 下界 ⇒ minimax 值恰为 3/25 |

**结论**　K=2、floor=3/5、一个全观测样本 `(Y,V)` 的审计标签设置下，随机化单样本规则的极小极大 regret 精确等于 `3/25`（前作 `unlabeled-judge-minimax` 的 Theorem B，机器证书在 `rounds/round5_output/verify_cert5.py`）。

**边界**　仅形式化 Theorem B 的 minimax 值及其上下界。前作其余结论（Theorem A/C/D、一般 K、无标签 K=4 等）没有形式化；`IsWorld` 按 `Main.lean` 中的定义固定 K=2，不覆盖其他 K 或 m。
