# 方向 06 延伸：有限真值审计与最优顺序决策 — 结论性短稿

（模型：3 位评委、三类分歧各 c=1/5、floor 3/5、可购买 2 次真实标签；静态 = 先定审计类对，顺序 = 先审一类再按结果选第二类）

## 0 结论

| 量 | 值 | 状态 |
|---|---|---|
| 静态两次审计 V_static | **0.0957432390604** | 闭式 + 双侧证书夹逼 [0.0957432356, 0.0957433849]，gap **1.64e-7** |
| 顺序两次审计 V_seq | **≈0.0826226**（LP 点估计） | 严格 [0.08262239, 0.08599983]，gap 3.38e-3（**上界未闭合**） |
| 顺序优势 | **≈1.3121 个百分点** | 合作者区间 1.3118–1.3122 pp ✓ |

## 1 模型（冻结口径）

- 世界 `r=(r1,r2,r3)∈[0,1]^3`；类 k = 评委 k 为少数派的题，概率 c；一致类 1−3c 无悔损。
- `acc_MAJ = 1−c(r1+r2+r3)`，`acc_i = 1−c+c(r_i−r_j−r_l)`；可行域 `acc_i ≥ 3/5 ⟺ r_i−r_j−r_l ≥ −1`。
- 动作 {MAJ,J1,J2,J3}；`R(r,a) = max_a' acc − acc_a`。
- 等价分区：`max r_i ≤ 1/2` → MAJ 最优；否则 `argmax r_i` 最优（由 `acc_i−acc_j=2c(r_i−r_j)`、`acc_i−acc_MAJ=c(2r_i−1)`）。
- 审计：指定类 k → Bernoulli(r_k) 样本；静态设计是类对分布，顺序第二类可依赖 (k1,x1)。

## 2 静态：闭式解 + 最优策略

**闭式（对偶 4 世界族）** 取 `u=1−p, g(q)=(1−q)²(1−2q), f(u)=u(4−u−2u²)/5`：

    V_static = max_{u,q}  [ g(q)·f(u) + u²(1−2q)(2q−q²)/5 ] / (3g(q)+u²)

最优 `(u*,q*) ≈ (0.606516845, 0.017056909)`（`p*≈0.393483155, t*≈0.116136085`），得 0.0957432390604。
对偶 λ：3 个 `(p,1,p)` 排列世界各权 `(1−t)/3` + 1 个 `(q,q,q)` 权 `t`。

**最优对称策略**：均匀抽异类对 `{i,j}`（k=第三类）：
`(1,0)→J_i`；`(0,1)→J_j`；`(1,1)→½(J_i+J_j)`；`(0,0)→q_s·MAJ+(1−q_s)·J_k`，**q_s ≈ 0.52203284**。
（q_s=0.53 给 0.095939，偏高 2e-4；必须调到 0.52203。）

**对照值**：不审计 0.2；固定单对 (0,1) 0.1339；同类对 (k,k) 0.2；均匀随机二抽 0.0976；最优 0.095743。

**证书**（`static/`）：下界 = 4 个有理世界 + 有理权、Fraction 枚举 6 类对×确定性规则 → `L=2393580890431935179558902633/25×10^27 = 0.0957432356`；
上界 = 有理策略 q_s=52203284/10^8，4 个 argmax 分区三次多项式张量 Bernstein 系数界 + 自适应剖分，749 盒深 29 → `U=957434/10^7 = 0.0957434`（实算最紧 0.0957433849）。

## 3 顺序：值、策略、未闭合

- LP 切平面（165 维顺序策略 × 追加世界）：下界 0.08262262、最坏点 0.08262403 起收敛到 ≈0.0826226。
- 严格下界（14 个有理世界 + 有理权，Fraction 反向归纳）：`L = 103278092243681293129/1250001250000000000000 = 0.08262239`。
- 严格上界（对称策略 + 区间 B&B）：`U = 1127217/13107200 = 0.08599983`（松，未闭合）。
- 最优顺序策略结构（定性）：首类均匀 1/3；x1=1（该评委“对”）→ **复审同类**；x1=0 → 改审另一类；
  两次都“对”跟该评委；两次都不确定时偏向 MAJ、留小比例给剩余评委。
- 顺序优势 = 0.0957432 − 0.0826226 ≈ 0.0131206 = 1.3121 pp（合作者 1.3118–1.3122 pp）。

## 4 策略切换（参数 a、c 扫描，float）

- 可行域：`a ≤ 1−c`（`max_r min_i acc_i = 1−c`）。
- 松散域（a ≤ 1−2c）：`V_static/c = 0.47863`、`V_seq/c = 0.41298`、`gap/c = 0.06566` 恒定 4 档 c → **值与 gap ∝ c，与 a 无关**（E 对 c 线性，抽样只依赖 r）。
- 顺序优势归零：经验 `a* ≈ 1 − 5c/3`（c=0.10/0.15/0.20/0.25 → a*≈0.84/0.76/0.68/0.59）；机理：对偶支撑 `(p,1,p)` 中非少数派 acc=1−2c，a 越过它后支撑向内退。
- gap=0 两形态：(i) 域压缩到 V=0；(ii) 平台 `V_static=V_seq≈0.2c`，自适应无增益。
- 证明骨架（未证）：把 c 提出来做尺度化：`E(r; c) = c·E_{c=1}(r)`，故 V、gap 对 c 齐次；a 只进入可行域约束。

## 5 与 06 已有结果（PR #4）的关系与定位

- 06 已有（`E:\mine\ideas\06\experiments\MilkGin\unlabeled-judge-minimax\REPORT.md:29-32`）：审计标签 m=1 精确 3/25=0.12；m=2 下界 0.07756；率 `Θ(m^{-1/2})`（常数松）；K=4 随机化 3/10 精确；K=3 随机化 [0.20780, 0.21240]。审计样本是 i.i.d. 全标签（Y,V）样本。
- 本延伸的增量：① 把审计通道换成**按类限定的二元查询**（每类一个 Bernoulli）；② **设计维度**：静态随机化类对 vs 顺序自适应；③ 精确闭式与 1.6e-7 夹逼；④ 参数 (a,c) 的切换边界。
- 竞争/查重口径：Active Model Selection、Best-Arm Identification（固定置信/固定预算，样本复杂度）文献密集 → 中等；LLM judge 顺序标注设计已有 SOLD（arXiv:2611.29416）等；源论文 arXiv:2612.11523。本延伸的差异点是**极小极大悔损 + 类限制审计 + 精确小预算值**。

## 6 未闭合清单

1. V_seq 严格上界松（gap 3.38e-3）：需 Bernstein/按 argmax 分区的多项式界收紧（本轮只对上界做了区间 regret 解耦）。
2. 顺序最优策略的有理参数未提取（只给了定性结构 + LP 数值）。
3. V_static 的代数闭式（极小多项式）未给：现有的是 2 变量变分闭式 + 数值最优 (u*,q*)，数值 0.0957432390604。
4. 切换边界 `a* ≈ 1−5c/3` 为拟合猜想，未证；`gap ∝ c` 只做了 4 点数值（未写成定理）。
5. (a,c) 扫描全是 float 网格，非证书。

## 7 复算命令

```powershell
$py='C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe'
# 静态证书（约 80s，末行 ALL PASS: static certificate verified.）
& $py direction-06-sequential-audit\static\certify_static.py
# 顺序证书（末行 ALL PASS）
& $py direction-06-sequential-audit\seq\certify_seq.py
# 闭式对偶数值最大化 / 切换扫描（float）
& $py direction-06-sequential-audit\cutplane_static.py
& $py direction-06-sequential-audit\seq\cutplane_seq.py
& $py direction-06-sequential-audit\switch\scan_switch.py
```

## 8 文件

- `static/cert_static.json`、`cert_static` 复核脚本 `certify_static.py`、`REPORT-static.md`
- `seq/cert_seq.json`、`certify_seq.py`、`REPORT-seq.md`
- `switch/scan.csv`、`scan_switch.py`、`REPORT-switch.md`
- `CLOSED_FORM_STATIC.md`、`bernstein_ub_static.py`、`cutplane_static.py`、`seq/cutplane_seq.py`、`RESOURCE_POLICY.md`（一切重计算都在本地 Windows 跑）