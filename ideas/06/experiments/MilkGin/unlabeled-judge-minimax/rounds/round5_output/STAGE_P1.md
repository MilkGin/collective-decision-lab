# STAGE_P1.md — P1 K=3 floor 3/5 随机化检查点

定义沿用第一轮（K=3、floor=3/5、8 票型、4 动作 MAJ/J1/J2/J3、p∈单纯形、随机化点规则 q(p)）；基线 `final_output/certificates4.json` SHA-256=`81417df4c4356a54e80be70200046295640702c80e3d82348cde31c1db220ae2` 已核验，第四轮基线不改写。

## 已证结果（新上界）
- 第四轮基线：`L0=(22−4√10)/45≈0.20779754131836625`，`U4=2169975157/10000000000=0.2169975157`，gap≈0.009199974381633752（4813 叶精确有理树）。
- **第五轮新上界**：在第四轮 4813 叶树基础上继续分裂（新增 4771 次精确半空间测试），得到 9584 叶精确有理决策树规则 `q(p)`：
  - `U5 = 1062002243/5000000000 = 0.2124004486`
  - 严格改进：`U4−U5 = 45970671/10000000000 > 0`
  - gap 与基线 L0 比较：`U5 − L0 ≈ 0.004602907281633761 ≤ 0.005`（精确判定 `gap≤1/200` 已在 `verify_cert5.py` 中以 Q(√10) 精确比较通过）
  - 证书：`certificates5.json` item `K3_floor_rand` 的 `upper`（`type=decision_tree_rule`，`n_leaves=9584`，`encoding=exact_rational_sparse_dual`），每叶 q 为有理单纯形点，dual 为精确有理稀疏乘子；验证器逐叶核验 `G^T λ=c`、`λ≥0`、`λ·g≤U5`，且全局最大值恰为 U5。
  - 树叶统计：9584 叶，9583 个内部半空间测试，最大深度 183，平均深度 45.7524；取到 U5 的最坏叶唯 1 个。
- 下界：本轮未找到严格 >L0 的精确证书；P1 item 的 `lower` 沿用第四轮 Q(√10) 三 world 精确对手 `(22−4√10)/45`，并附第四轮有理 aux 下界 `26284311/126490000`（两者均由 `verify_cert5.py` 重算通过）。当前界：
  `[(22−4√10)/45, 1062002243/5000000000]`，gap≈0.00460290728，未闭合（`exact=false`，`status=bounded_improved_round5_gap_le_0.005`）。

## 探索记录与卡点（非证书结论，明确不算定理）
- 精确点值 LP 全局搜索最坏 p（Nelder-Mead / DE / 随机采样）最高浮点值仅在 p0=`r3_work/opt_qsqrt.npy` 附近达到 `0.2077975575`，仅比 L0 高约 1.6e-8，判定为 LP 数值容差量级，不能作为精确新下界；当前无可靠证据存在 V(p)>L0。
- 最坏点 p0 非对称（S3×互补对称平均后 V 降至约 0.1941），V(p) 非凹，故不能仅靠对称化求解 p*。
- 分片仿射 q(p) 在单叶 cell 的数值上界可到约 0.1995，但双线性/二次目标在 (p,z) 耦合多面体上的纯标准库精确证书（McCormick 过松、SOS/手写分数证书未完成）未解决，未进入证书。
- 本阶段最终采用可精确对偶验证的精确有理决策树继续分裂（每叶有理 q + 精确有理 dual），达到目标 gap≤0.005；未闭合到 L0，理想 gap≤0.002 未达。瓶颈：精确上界证书类型仍受决策树分片精度限制，新 lower 未能超过 L0。

## 文件与验证
- 证书：`certificates5.json` item `K3_floor_rand`（lower + aux_rational_lower + upper 完整）；
- 验证日志：`final_work/verify5.log`（`ALL PASS ... K3_floor_rand ... U=1062002243/5000000000 ... status=bounded_improved_round5_gap_le_0.005`）；
- 中间精确叶数据：`final_work/exact_leaves_r5.pkl`（非交付物，128 MB）；构建脚本：`final_work/batch_tree.py`（分裂）、`final_work/exactify5.py`（精确化）、`final_work/build_cert5.py`（证书打包）。