# [06] 有限真值审计与最优顺序决策：极小极大精确解、极小多项式与切换边界

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 06（延伸自 06 无标签评委聚合） / MilkGin / sequential-audit |
| 类型和进度 | 理论推导 + 精确证书。主结果均已严格闭合：静态/顺序值双侧界与极小多项式、平台区间 [3/2,1+h*] 与 ψ 窗口 [1+h*,1+h_q]、**κ*=1+h_q 闭合（c_proof=0.118510）**、静态 ψ 窗口严格括号 **[5/3, 1.669]**、一般 κ 对偶连续段 **[1.82, 2.00]**、V_seq(2) 的 t*/s* 43 次不可约；V_seq(2) 的极小多项式仍 [未闭合] |
| 关联任务 | 本地委托：把 06 方向延伸按 08 的完成度补齐（严格上下界、极小多项式、参数切换边界、顺序常数、对偶证书、驻点解析认证）；R5–R9 追加：平台连续区间、κ* 闭合、静态 ψ 窗口、一般 κ 对偶、V_seq 代数刻画 |
| 基线版本 | `d85f6fa914545693bbd8f466f274854cf4f79c13`（lania02 main） |
| builds_on | `ideas/06/experiments/MilkGin/unlabeled-judge-minimax`（PR #4，`d657549`）的有限真值审计问题；本篇研究「先审计若干位真值再决策」的两步游戏，静态 vs 顺序两类信息结构 |
| 工具与分工 | 豆包（superagent：并行子代理做精确证书/消元/切换边界/驻点区间认证，本机 Windows Python 3.12，numpy/scipy/sympy 1.14，OMP≤4）；MilkGin 定范围与验收 |

## 假设与判据

**模型（冻结，见 `MODEL.md`）**。三位二元评委，世界由类分歧概率表示：类 k 以概率 c 成为少数派（基准 c=1/5），其余两位评委准确率满足下限 a（基准 a=3/5）。世界 r=(r1,r2,r3)∈[0,1]^3。

- 准确率：acc_MAJ=1−c(r1+r2+r3)，acc_i=1−c+c(r_i−r_j−r_l)；动作集 {MAJ,J1,J2,J3}；悔损 R=max acc−acc_a。
- 等价 d 坐标：d_0=r1+r2+r3，d_i=1−r_i+r_j+r_l；R=c(d_a−min d)；可行域 D(a,c)={d_i≤κ}，κ=(1−a)/c（基准 2）；h=κ−1。分区：max r_i≤1/2 ⟹ MAJ 最优，否则 argmax=argmax r_i。
- **静态（static）**：先选类对（可随机化），看这两位对两道审计题的回答，再选动作。
- **顺序（sequential）**：选 k1 看 x1，再按 (k1,x1) 选 k2 看 x2，再选动作。
- 目标值 V_static、V_seq 是对世界取 sup、对策略取 inf 的极小极大悔损（占 acc 绝对值单位）；F=V/c 为 d 单位的标度化悔损；gap=F_s−F_q。

**判据**。任何数必须给出双向证书：下界 = 有限个有理世界 + 有理权（Fraction 精确枚举/反向归纳）；上界 = 有理策略 + 多项式 Bernstein/Taylor 分支定界（B&B）或驻点区间认证。gap≤1e-6 记「严格双边界」；代数数极小多项式须给出不可约性证明（mod p 不可约 ⇒ Q 上不可约）。**证伪判据**：若存在先验冲突策略或分点使 gap 严格为正，则否定「κ*=5/3、平台延至 1.64」的旧拟合（已被 R5–R7 推翻，见 §结果）。

## 方法与复算

环境：Python 3.12（numpy/scipy；sympy 仅因式分解/消元用）；OMP≤4 单进程；判定性证书只用标准库 + Fraction。所有脚本路径为相对实验根目录（`_ROOT`，由 `__file__` 推出），不含本机绝对路径。从本目录运行（完整清单与耗时见 `REPRODUCE.md`）：

```powershell
python static\certify_static.py        # 静态：证书复算（ALL PASS，约 3 s）
python seq\certify_seq.py              # 顺序：证书复算（ALL PASS，约 13 s）
python close\minpoly\verify_all.py     # V_static 极小多项式消元链重建（约 2 s）
python close\stat_cert\stat_cert.py    # 顺序策略驻点解析/区间认证 + 运行时全局根隔离（约 32 s）
python close\stat_cert3\stat_cert3.py  # 3 参族驻点解析/区间认证 + 运行时全局根隔离（约 35 s）
python close\switch2\platform_cert.py  # 顺序侧平台点 F=2κ−3 精确证书（9 个有理格点，已被 R5 连续定理覆盖）
python close\static_dual\static_dual.py # 静态对偶世界族 + 平台定理（[3/2,8/5]，已被 R5 扩展）
# R5–R9 关键入口
python close\round5\platform_end\check_platform_end.py  # R5 平台区间/终点/静态 ψ 窗口（4 行 PASS）
python close\round5\window_static_ext.py                # R5 静态 960 策略 gap'≥0 于 [LO,HI]
python close\round5\window_seq_ext.py                   # R5 顺序 6912 策略 gap'≥0（精确 min_on）
python close\round7\kstar_struct\check_local_kstar.py   # R7 κ*=1+h_q（27 项 ALL PASS）
python close\round7\static_dual_analytic\check_r7.py    # R7 18 点对偶证书 + KKT 残差
python close\round8\static_window\check_r8b.py          # R8 6 设计证书（1.674/1.675/1.68）
python close\round8\lead_check\indep_check_r8.py        # R8 独立复核（自写 Fraction 区间 B&B）
python close\round9\static_window\check_r9.py           # R9 静态窗口 6 点 STRICT（6 PASS / 0 OPEN）
python close\round9\static_window\validate_env.py       # 包络安全校验
python close\round9\static_dual_analytic\check_r9.py    # R9 对偶：5 PASS / 3 OPEN（--recompute）
python close\round9\kstar_struct\check_r9_tight.py      # R9 c_proof=0.118510（ALL PASS）
python close\round9\vseq_algebra\vseq_r9.py             # R9 V_seq 消元链（exit 0，~270 s）
python close\round9\vseq_algebra\check_r9.py            # R9 xA 48 因子复核（exit 0，~27 s）
```

**方法链**：

1. 静态最优值有二参闭式变分（策略：异类对均匀；10→J_i，01→J_j，11→½(J_i+J_j)，00→q_s·MAJ+(1−q_s)·J_k），最优 u*≈0.6065168391541685，q*≈0.0170569014670679（400 位，`hp_values.txt`），V_static≈0.09574323906。
2. 顺序最优策略由 165 维切平面 LP 得到并按 S3 对称化：根均匀；x1=1 复审同类，x1=0 另选一类；四个叶子上的 MAJ/J 权重为有理数（见 `seq\cert_seq.json`）。
3. 上界：有理策略 + Bernstein/Taylor B&B（`static\certify_static.py`、`seq\certify_seq.py`、`close\seq_ub2\*`、`close\round7–9\*`）；驻点侧用 Krawczyk 算子 + Hessian 负定做解析/区间认证。
4. 极小多项式：V_static 由闭式变分 resultant 消元（deg 40 → 17 → 9 次因子）证 9 次（mod 7/19 不可约）。V_seq(2)：KKT 6 元系统 → 消元得 t*、s* 的 43 次多项式（QQ 不可约 + mod p 见证）；V 本身的极小多项式未取得。
5. 切换边界/参数：R5 证平台区间 [3/2,1+h*]、ψ 窗口 [1+h*,1+h_q] 与 κ* 下界；R6–R7 证 κ* 上界（ε0=1/100 内 gap_F≥(35/4374)Δ²）；R8–R9 把 c_proof 提到 0.028492→0.118510；R6–R9 用轨道先验与 6 设计混合定价静态 ψ 窗口。

## 结果与差异

| 量 | 值 | 单位 | 状态 |
|---|---|---|---|
| V_static | 0.09574323906 | acc | 严格双边界 [0.0957432356, 0.0957434]，gap 1.64e-7 |
| V_static 极小多项式 | 次数 9（本原整系数，`close/minpoly/minpoly_V.txt`） | — | 已证（mod 7/19 不可约） |
| V_seq | 0.08262262 | acc | 严格双边界 [0.08262261563, 0.08262339847]，gap 7.83e-7 |
| 顺序策略驻点认证 | 驻点盒上界 0.0826226916；Krawczyk 存在 + Hessian 负定唯一 | acc | 已证（`close/stat_cert`） |
| 3 参顺序族证书 | 驻点盒上界 0.0826226687；全局根隔离 4 根 | acc | 已证（`close/stat_cert3`）；参数空间未区间认证 |
| 顺序优势 V_static−V_seq | 1.3121 | 百分点 | 严格双边界 [1.31198, 1.31208] |
| κ≥2 静态/顺序常数 | 0.4787162·c / [0.4131131, 0.4131229]·c | acc | 已证（双侧证书） |
| κ≤3/2 | V_static=V_seq=0，gap=0 | — | 已证（命题 2） |
| κ∈[3/2,2] 恒选 MAJ 上界 | 2κ−3 | d 单位 | 已证（命题 3） |
| **平台区间（gap=0）** | **κ∈[3/2, 1+h*]，1+h*=1.602147977452924…** | d 单位 | **[已证]**（R5；h* 为 2h³−h²−2/27=0 唯一实根） |
| **ψ 窗口** | **κ∈[1+h*, 1+h_q]，h_q=(5+√105)/24=0.6352896152483166…；F_s=F_q=cψ(h)** | d 单位 | **[已证]**（R5） |
| **κ*** | **κ* = 1+h_q = 1.6352896152483166…** | — | **[已证]**（R5+R7+R8+R9） |
| **局部 gap 系数** | Δ=h−h_q∈(0,1/100] ⟹ gap_F ≥ c_proof·Δ²，**c_proof = 293601280/2477445507 ≈ 0.118510**（ε0=1/50: ≈0.109881） | F 单位 | **[已证]**（R9；R7 35/4374≈0.008002，R8 0.028492） |
| **静态 ψ 窗口右端** | F_s≥cψ(h) 于 κ∈[1.6021,5/3]；F_s<cψ(h) 于 κ=1.669/1.670/1.672/1.674/1.675/1.68 ⟹ **严格括号 [5/3, 1.669]** | d 单位 | **[已证]**（R6+R8+R9）；数值交叉 (1.6666,1.6668) [数值]；精确代数刻画 [未闭合] |
| **一般 κ 静态对偶** | 18 个有理 κ 点精确下界（R7）+ **连续段 κ∈[1.82, 2.00] 闭合**（19 中心，dh=0.005），F_s≥L0_min≈0.424788；单点 κ=1.72 | d 单位 | **[已证]**（R9）；I 档 h=0.70 失败、κ_entry/κ_switch [未闭合] |
| **V_seq(2) 代数** | t*, s* 各 43 次不可约（QQ 不可约 + mod p 见证 p=163,421,443,521,607,1229,1289）；V_acc=0.0826226658548702，V_F=0.4131133292743510；V 极小多项式 | — | t*/s* **[已证]**；V 极小多项式 **[未闭合]** |
| 1.64 / 1.636 顺序 gap 证书 | gap/c>0（历史版本，已被 κ* 定理取代） | — | 已证（`close/switch2/gap_cert.json`、`close/round6/seq_upper`） |

**与基线的差异**：基线（unlabeled-judge-minimax）研究无标签聚合的 minimax；本实验把「有限真值审计」做成两步决策游戏，给出静态与顺序两类信息结构的精确极小极大值、静态值的代数次数、参数 (a,c) 的切换边界与 κ* 的精确位置。两者共享同一套「有限世界混合下界 + 多项式上界证书」的工具链。

**证伪记录**：κ*=5/3 与「平台公式延至 1.64」的旧拟合被严格否定；进一步 R5–R7 证得平台终点 1+h*≈1.60215，κ*=1+h_q≈1.63529（1.60≤κ*≤1.65 的旧括号已被闭合）。

## 失败尝试与边界

- **粗网格 + SLSQP 会低估 sup**（曾把 sup 低估 ~0.03）：早期 κ 扫描的静态上界不可信，已废弃并改用 Bernstein/Taylor B&B 证书；数值结果仅作探针。
- **切平面 LP 的裁剪导致 resultant 偏差**：`minpoly_lll.py` 的 LLL 整数关系扫描把 9 次关系误判为 4 次伪关系（系数过大），改为精确消元路线。
- **静态 LP 对偶退化**：单世界下界为 0，必须手工做轨道混合。
- **对称族限制造成假交叉点**：R6/R7 报告的静态 ψ 窗口数值括号 (1.675,1.68) 是「3 对设计均匀 1/3 + 逐对相同 00 混合」参数化产物；R8–R9 的 960 纯策略 LP + kink 感知候选世界发现对角设计 (k,k) 支撑与设计权重混合更优，数值交叉下移到 ≈5/3，严格上界推到 1.669。
- **区间 Newton 不收缩**（N 半径 ≈1.0005–1.0023·X 半径）：改用 Krawczyk 算子；R8 的 Krawczyk 用浮点近似逆（只算点盒），R9 改用精确 Fraction 伴随阵/行列式求逆后才通过连续段。
- **静态 B&B 假象**：R7 旧 `worst` 口径把已剪枝盒界与 (1,1,1) 角点混入导致 1.0/c 假象（已修）；R8 的 1.68 对称族薄边距（2.9e-6）未闭合，改用 6 设计计划。
- **R9 静态 1.672 之前是 borderline**（R8 包络 margin 6.87e-9）：Taylor 中心展开 + 可行域顶点感知包络在 R9 闭合 1.672（margin 1.85e-6）。
- **R9 对偶 h=0.70**：cond≈78.4、q0 方向收缩 1.78，陷局部根（I 档其它中心 0.72–0.79 包含成立）；E−L 过渡段 0.75–0.79 非紧 slack 为负。
- **V_seq(2) 消元**：R8 t/s 43 次多项式候选 → R9 证不可约；V 极小多项式路线 A 最后 Res_t(Pt*,K) 爆炸（K deg_t=101, deg_V=6）；xA 侧 48 次二元因子仍含 t。
- **未闭合**：(1) 静态 ψ 窗口 1.669 margin 3.84e-7 偏薄；交叉点精确代数方程未得。(2) 一般 κ 对偶连续段仅 [1.82,2.00]（+1.72）；h=0.70、I 档过渡段、κ_entry/κ_switch 严格夹逼、活动集符号分解、L≥cψ 未得。(3) V 极小多项式、xA 单变量化、V 次数与全局最优性证未得。(4) ε0>1/30 受先验窗 h_q+ε0≤2/3（max ε0=(11−√105)/24≈0.031377）限制；D 下界未闭合（证明不用）。(5) 3 参顺序族参数空间 (mA,nB,w) 未区间认证；立方体外负根未隔离。详见 `PAPER.md` §10。
- 不能推出的结论：不能由 κ=1.625 的数值正 gap 断言其严格性（现已被 κ* 定理覆盖）；不能由 mod p 不可约省掉 Gauss 引理的论证。

## 交接

- **复核者优先查**：`static/cert_static.json`、`seq/cert_seq.json` 的 lower 世界/权（是否在 D 内、和是否为 1）与 upper 盒数；`close/stat_cert/stat_cert.py` 的 Krawczyk 包含与 Hessian 主子式；`close/round9/static_window/cert_r9.json` 的 6 点 STRICT；`close/round9/static_dual_analytic/cert_interval.json` 的 [1.82,2.00] 连续段与 960 策略枚举；`close/round9/kstar_struct/check_r9_tight.json` 的 c_proof；`close/round9/vseq_algebra/vseq_r9.json` 的 43 次多项式与 mod p 见证。
- **下一项最有价值的检验**：静态窗口交叉精确代数刻画与 1.669 margin 加厚；一般 κ 对偶把连续段扩到 [1.70,2.00]（I 档/过渡段）；V_seq(2) 极小多项式（换消元序/模 p）；ε0 突破先验窗。
- 目录：`static/`、`seq/`、`switch/`（早期）、`close/minpoly/`、`close/seq_ub2/`、`close/stat_cert/`、`close/stat_cert3/`、`close/switch2/`、`close/static_dual/`（至 PR #18 前）；**`close/round5/`–`close/round9/`（R5–R9 脚本、证书、RESULT.md，每轮顶层有汇总）**；`PAPER.md`（主稿 v4）、`REPRODUCE.md`、`LITERATURE.md`、`MODEL.md`、`CONCLUSION.md`。
- 共享文件（首页、项目索引、书目）由整合者另行更新；仅 fork 分支 `06/MilkGin/sequential-audit`，PR #18 保持 Draft。