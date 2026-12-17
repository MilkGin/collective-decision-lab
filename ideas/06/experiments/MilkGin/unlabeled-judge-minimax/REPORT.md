# [06] 无标签评委聚合的精确 minimax 理论（A1 五轮成果与独立审计）

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 06（接 08/11） / MilkGin / unlabeled-judge-minimax |
| 类型和进度 | 理论推导 + 精确证书（五轮计算由豆包完成，MilkGin 独立审计）；主要结果已证/精确闭合，部分仍为严格界或未做 |
| 关联任务 | 卡 A1：arXiv:2612.11523（AAAI-27）Theorem 2 留下的全局 minimax 值与审计标签问题 |
| 基线版本 | `e549c6dbd3f8bd7ae16e0c4ae4cbe55410c4cfb8` |
| builds_on | 五轮交付目录（见下）；独立审计脚本与结果（`audit/`） |
| 工具与分工 | 豆包（五轮 PLAN/solve/certificates/verify/REPORT/PAPER_SKETCH）；MilkGin（独立审计脚本 `audit_*.py`，不 import 豆包验证器） |

## 研究问题与冻结定义

K 个二元评委，world 为联合分布 $P(Y,V_1,\dots,V_K)$，编码 $u_v=P(Y=1,V=v)$、$w_v=P(Y=0,V=v)$，可观测 $p=u+w$（完整联合投票分布）。动作集 $\{\mathrm{MAJ},J_1,\dots,J_K\}$；MAJ 平票公平硬币；准确率 $\mathrm{acc}_a=\sum_v[u_vs_a(v)+w_v(1-s_a(v))]$；regret 为相对 world 内最优动作的准确率差。主 world 类 $\mathcal W_K$：先验 $P(Y=1)=1/2$，所有评委边际准确率 $\ge3/5$；另有去 floor 类 $\mathcal W_K^0$。无标签规则 $q(p)$ 只依赖 $p$。审计标签模型：规则另见 $m$ 个 i.i.d. 全观测样本 $(Y^t,V^t)\sim P$，风险 $\inf_{\text{rule}}\sup_{P\in\mathcal W_K}\mathbb E[\text{regret}]$。定义详见 `a1-unlabeled-judge-regret/doubao_output/PLAN.md`（第一轮冻结，后续未改）。

## 结果总表（均已独立审计）

| 结果 | 结论 | 状态 |
|---|---|---|
| Theorem 2 两世界子博弈（K=3, floor） | det 1/10、rand 1/20（复现原文见证） | 精确 |
| K=2 floor / 无下限 | 1/5 / 1/2（det=rand） | 全局精确 |
| K=3 floor 确定性；K=3 无下限 | 2/5；det=1、rand∈[1/2,2/3] | 精确 / 有界 |
| 一般 K≥3 确定性全局值 | **= 2/5**（统一证明：常动作 J1 上界 + 4 状态构造下界） | 已证 |
| **K=4 floor 随机化** | **精确闭合 = 3/10**（4-world 对称对手下界 + 常规则 q=(0,1/4×4) 对偶上界） | 全局精确 |
| **K=3 floor 随机化** | `(22−4√10)/45 ≈ 0.2077975413 ≤ V ≤ 1062002243/5000000000 = 0.2124004486`，gap 0.0046029073（9584 叶精确决策树，38336 个对偶） | 有界（未闭合） |
| K=5 floor 随机化 | `[268117/1000000, 8/23]` | 有界 |
| 常规则最优值 | K=6: 1/3；K=7: 42/115；**一般 K≥2 常规则最优值闭式公式**（$d_0(K)$、$M_{\min}(K)$、$V_{\mathrm{const}}(K)$ 统一证明） | 已证 + 精确对偶 |
| 状态依赖 vs 常规则 | K=3：0.2124 < 2/7，状态依赖严格更优；K=4：3/10 = 常规则值，不能打破 | 已证 |
| **审计标签 K=2 floor m=1** | **精确闭合 = 3/25**（Ytie 规则 + 8 结果 Bayes 下界，7 条多项式恒等式验证） | 全局精确 |
| 审计标签 K=2 floor m=2 | 下界 `155115863569/2000000000000 ≈ 0.07755793`（6 world、64 序列），上界 1/5 | 有界 |
| 审计标签 K=2/3 floor m=1,2,3 下界 | K=2: 3/25, 2/27, 27/512；K=3: 3/25, 2/27, 27/512（上界：K2 1/5，K3 0.2124） | 有界（m=1 K2 已精确闭合） |
| 审计标签 m→∞ 率 | `6/(625√m) ≤ V_m^rand(K,3/5) ≤ (K+1)/√m`，即 Θ(m^{-1/2})，全 K≥2 floor | 已证（常数松） |
| 未做/开放 | K=3 随机化闭合、K=2 m=2 精确值、K=5 闭合、K=6/7 全局、一般 K 随机化下界/极限、Lean | `not_done`/open |

## 目录结构

```
a1-unlabeled-judge-regret/doubao_output/   第一轮（Theorem 2 见证、K=2/3 基线、K=3 随机化首界）
rounds/a1x_output/                         第二轮（一般 K 确定性 2/5、K=3 U 压到 0.2399）
rounds/r3_output/                          第三轮（K=3 U 到 0.2349、K4/K5 上界、审计标签率）
rounds/final_output/                       第四轮（K=4 精确闭合 3/10、K=3 U 到 0.2170、全 K 常规则公式、P2 小 m 下界）
rounds/round5_output/                      第五轮（K=3 U 到 0.2124 gap≤0.005、K=2 m=1 精确 3/25、K=2 m=2 下界、K5 下界）
audit/                                     独立审计脚本（audit_a1.py / audit_a1x.py / audit_r3.py / audit_r4.py / audit_r5.py）与结果（AUDIT_RESULT1–5.md）
PAPER_SKETCH.md                            论文提纲（第五轮版，复制自 rounds/round5_output/PAPER_SKETCH5.md）
```

## 复算与验证

```bash
python rounds/round5_output/verify_cert5.py     # 纯标准库精确验证；含 4 个基线 SHA 校验
python rounds/round5_output/solve5.py --out tmp.json   # 重跑生成语义等价证书
python -m tools.check_submission --base origin/main    # 目录合规
python lab.py verify
python -m unittest discover -s tests -v
```

独立审计（在原始工作区 `d:\do\cards\a1x-complete-label-free-minimax\` 运行；脚本已归档于 `audit/`）：五轮审计 `audit_a1.py`、`audit_a1x.py`、`audit_r3.py`、`audit_r4.py`、`audit_r5.py` 均 **FAILS: 0**；各轮 `solve*.py` 重跑均生成与交付 JSON 语义相等的证书。第五轮 `audit_r5.py` 重算了 9584 叶树全部 38336 个对偶、K=2 m=1 的 Bayes 下界与 Ytie 规则 7 条多项式恒等式、K=2 m=2 的 64 序列 Bayes 风险、K5 4-world 下界。

## 失败尝试与边界

- 所有机器可验证结论只用精确有理数或 Q(√10) 代数数；浮点只用于搜索候选，不进入证书。
- 未闭合/未做项均如实标注：K=3 随机化 gap 0.0046（贪心树收益递减）；K=2 m=2 上界仍为忽略样本的 1/5；K=5 下界仅微调至 0.268117；K=6/7 全局状态依赖、一般 K 随机化极限、Lean 未做。
- 独立审计由 MilkGin 完成，非第三方外部评审；撞车检查截至 2026-12-17 仅见 arXiv:2612.11523 v1，检索未穷尽。
- 证书 JSON 较大（`round5_output/certificates5.json` 9.7 MB、`final_output/certificates4.json` 4.9 MB），均为纯文本精确证书。
- 本实验不改写前三轮基线；基线 SHA 由 `verify_cert5.py` 逐项校验。

## 交接

下一步：① 把 `PAPER_SKETCH.md` 写成正式论文；② 可选继续攻 K=2 m=2 精确值与 K=3 随机化闭合；③ 第三方独立复核/Lean 形式化；④ 投稿前再做一次穷尽性撞车检索。维护者若要收录，需另行更新 `ideas/06/README.md` 与首页索引（本实验不改共享文件）。
