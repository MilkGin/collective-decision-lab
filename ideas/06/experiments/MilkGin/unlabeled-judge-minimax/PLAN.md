# [06] A1：无标签评委聚合的精确 minimax 理论（汇总计划）

> 本目录归档卡 A1 的五轮研究（豆包计算 + MilkGin 独立审计）。定义沿用第一轮 `a1-unlabeled-judge-regret/doubao_output/PLAN.md`，全程未改。各轮的冻结计划分别见各 `rounds/*/PLAN.md`。

## 问题

K 个二元评委、可观测完整联合投票分布 p（不看真值 Y）、动作集 {MAJ, J_1..J_K}、主 world 类为平衡先验 1/2 且各评委边际准确率 ≥3/5；研究全局 minimax regret，以及规则额外看到 m 个 i.i.d. 全观测样本 (Y,V) 时的审计标签版本（风险 inf_rule sup_P E[regret]）。

## 五轮问题与判据

1. 第一轮：复现 arXiv:2612.11523 Theorem 2 两世界子博弈见证（det 1/10、rand 1/20）；K=2/3 小规模全局值；K=3 随机化首界。
2. 第二轮：K=3 随机化收紧；一般 K 确定性值 2/5 的证明/证伪；K=4/5 收紧。
3. 第三轮：K=3 随机化 gap 目标；审计标签率 Θ(m^{-1/2})；K=4/5 上界。
4. 第四轮：K=3 gap ≤0.01；K=4 精确闭合；K=5 收紧；K=6/7 常规则证书；一般 K 常规则最优值公式；审计标签小 m 严格界。
5. 第五轮：K=3 gap ≤0.005（理想 ≤0.002）；K=2 m=1/m=2 精确值或显著收紧；K=5 收紧；论文提纲与撞车检查。

## 判据与停止条件

- 每条数值结论须有精确证书（有理数/代数数），纯标准库验证器可独立复算；`solve*.py` 重跑生成语义等价证书。
- 闭合须 L=U 精确相等；未闭合须如实标 `bounded`，未做标 `not_done`，猜想标 `conjecture`，不把数值拟合写成定理。
- 单轮单目标卡住则交最紧证书界与瓶颈分析，继续其他目标。
- 基线不改写，SHA 逐轮校验。

## 目录与验证

- 轮次交付：`a1-unlabeled-judge-regret/doubao_output/`（第一轮）、`rounds/a1x_output/`、`rounds/r3_output/`、`rounds/final_output/`、`rounds/round5_output/`。
- 独立审计：`audit/audit_a1.py` … `audit/audit_r5.py` 与 `audit/AUDIT_RESULT1–5.md`（均 0 失败）。
- 主验证命令：`python rounds/round5_output/verify_cert5.py`。
