# [06] 有限真值审计与最优顺序决策：极小极大精确解、极小多项式与切换边界

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 06（延伸自 06 无标签评委聚合） / MilkGin / sequential-audit |
| 类型和进度 | 理论推导 + 精确证书；主结果均已给出严格双侧证书（静态/顺序值、极小多项式、κ* 严格括号、松域与退化域常数）；平台公式静态侧 [3/2,8/5] 已证、顺序侧仅 9 个有理格点闭合（见文末） |
| 关联任务 | 本地委托：把 06 方向延伸按 08 的完成度补齐（严格上下界、极小多项式、参数切换边界、顺序常数、对偶证书、驻点解析认证） |
| 基线版本 | `d85f6fa914545693bbd8f466f274854cf4f79c13`（lania02 main） |
| builds_on | `ideas/06/experiments/MilkGin/unlabeled-judge-minimax`（PR #4，`d657549`）的有限真值审计问题；本篇研究「先审计若干位真值再决策」的两步游戏，静态 vs 顺序两类信息结构 |
| 工具与分工 | 豆包（superagent：并行子代理做精确证书/消元/切换边界/驻点区间认证，本机 Windows Python 3.12，numpy/scipy，sympy 1.14 仅用于 QQ 因式分解）；MilkGin 定范围与验收 |

## 假设与判据

**模型（冻结，见 `MODEL.md`）**。三位二元评委，世界由类分歧概率表示：类 k 以概率 c 成为少数派（基准 c=1/5），其余两位评委准确率满足下限 a（基准 a=3/5）。世界 r=(r1,r2,r3)∈[0,1]^3。

- 准确率：acc_MAJ=1−c(r1+r2+r3)，acc_i=1−c+c(r_i−r_j−r_l)；动作集 {MAJ,J1,J2,J3}；悔损 R=max acc−acc_a。
- 等价 d 坐标：d_0=r1+r2+r3，d_i=1−r_i+r_j+r_l；R=c(d_a−min d)；可行域 D(a,c)={d_i≤κ}，κ=(1−a)/c（基准 2）。分区：max r_i≤1/2 ⟹ MAJ 最优，否则 argmax=argmax r_i。
- **静态（static）**：先选类对（可随机化），看这两位对两道审计题的回答，再选动作。
- **顺序（sequential）**：选 k1 看 x1，再按 (k1,x1) 选 k2 看 x2，再选动作。
- 目标值 V_static、V_seq 是对世界取 sup、对策略取 inf 的极小极大悔损（占 acc 绝对值单位）；F=V/c 为 d 单位的标度化悔损。

**判据**。任何数必须给出双向证书：下界 = 有限个有理世界 + 有理权（Fraction 精确枚举/反向归纳）；上界 = 有理策略 + 多项式 Bernstein 分支定界（B&B）或驻点区间认证。gap≤1e-6 记「严格双边界」；代数数极小多项式须给出不可约性证明（mod p 不可约 ⇒ Q 上不可约）。**证伪判据**：若存在先验冲突策略或分点使 gap 严格为正，则否定「κ*=5/3、平台延至 1.64」的旧拟合。

## 方法与复算

环境：Python 3.12（numpy/scipy；sympy 仅 `close/minpoly/step8_factor_r1.py` 用）；OMP≤4 单进程；判定性证书只用标准库 + Fraction。所有脚本路径已改为相对实验根目录（`_ROOT`，由 `__file__` 推出）。从本目录运行：

```powershell
python static\certify_static.py        # 静态：证书复算（ALL PASS，约 3 s）
python seq\certify_seq.py              # 顺序：证书复算（ALL PASS，约 13 s）
python close\minpoly\verify_all.py     # V_static 极小多项式消元链重建（约 2 s）
python close\stat_cert\stat_cert.py    # 顺序策略驻点解析/区间认证 + 运行时全局根隔离（约 32 s）
python close\stat_cert3\stat_cert3.py  # 3 参族驻点解析/区间认证 + 运行时全局根隔离（约 35 s）
python close\switch2\platform_cert.py  # 顺序侧平台点 F=2κ−3 精确证书（9 个有理格点）
python close\switch2\platform_fine.py  # 更细格点/相等轨迹扫描（约 6 s）
python close\static_dual\static_dual.py # 静态对偶世界族 + V_static(κ)=c(2κ−3) on [3/2,8/5]（约 20 s）
python close\switch2\finalize_certs.py # gap>0 证书汇总（κ=1.65、1.70）
python close\switch2\gap_cert.py 1.65  # 复跑 κ=1.65 顺序 B&B（2704 盒，较慢）
python close\switch2\lb_sweep.py       # κ 扫描的精确 Fraction 下界
```

**方法链**：

1. 静态最优值有二参闭式变分（策略：异类对均匀；10→J_i，01→J_j，11→½(J_i+J_j)，00→q_s·MAJ+(1−q_s)·J_k），最优 u*≈0.6065168391541685，q*≈0.0170569014670679（400 位，`hp_values.txt`），V_static≈0.09574323906。
2. 顺序最优策略由 165 维切平面 LP（`seq\cutplane_seq.py`、`seq\cont_cut.py`）得到并按 S3 对称化：根均匀；x1=1 复审同类，x1=0 另选一类；四个叶子上的 MAJ/J 权重为有理数（见 `seq\cert_seq.json`）。
3. 上界：给定有理策略，对 D 上每个区间的 Bernstein 系数取上界做分支定界（`static\certify_static.py`、`seq\certify_seq.py`、`close\seq_ub2\*`）；整立方体 [0,1]^3 的同款上界给「与 κ 无关」的常数（`upper_cube`）。驻点侧另用 Krawczyk 算子 + Hessian 负定做解析/区间认证（`close\stat_cert\stat_cert.py`、`close\stat_cert3\stat_cert3.py`）。
4. 极小多项式：由闭式变分构造 P(u,q)、Q(u,q) 做 resultant 消元（deg 40）→ 剥离边界重因子（R1 deg 17 = g8·g9）→ 取 q* 所在 9 次因子 g9 → 与 V 表达式联立求二次消元，得 V 的次数 36 特征多项式 T(V)=m_V(9)·m_27(27)；mod 7 与 mod 19 的分解均为单个 9 次不可约因子。
5. 切换边界：D(κ) 的几何命题直接解析证明；κ 下界用「轨道世界混合 + 反向归纳」的 Fraction 精确下界；gap>0 严格证书 = 静态精确下界 L_s + 顺序策略在 D(κ) 的 Bernstein B&B 上界 U_q（`close\switch2\gap_cert.py`）。

## 结果与差异

| 量 | 值 | 单位 | 状态 |
|---|---|---|---|
| V_static | 0.09574323906 | acc | 严格双边界 [0.0957432356, 0.0957434]，gap 1.64e-7 |
| V_static 极小多项式 | 次数 9（本原整系数，见 `close/minpoly/minpoly_V.txt`） | — | 已证（mod 7/19 不可约） |
| V_seq | 0.08262262 | acc | 严格双边界 [0.08262261563, 0.08262339847]，gap 7.83e-7 |
| 顺序策略驻点认证 | 驻点盒上界 0.0826226916；Krawczyk 存在 + Hessian 负定唯一 | acc | 已证（`close/stat_cert`） |
| 3 参顺序族证书 | 驻点盒上界 0.0826226687；Krawczyk 存在 + Hessian 负定唯一 + 全局根隔离 4 根 | acc | 已证（`close/stat_cert3`）；参数空间未区间认证 |
| 顺序优势 V_static−V_seq | 1.3121 | 百分点 | 严格双边界 [1.31198, 1.31208] |
| κ≥2（a≤1−2c）静态/顺序常数 | 0.4787162·c / [0.4131131, 0.4131229]·c | acc | 已证（双侧证书） |
| κ≤3/2（a≥1−3c/2） | V_static=V_seq=0，gap=0 | — | 已证（P1） |
| κ∈[3/2,2] 恒选 MAJ 上界 | 2κ−3 | d 单位 | 已证（P2） |
| 平台点 F_s=F_q=2κ−3 | 静态侧 κ∈[3/2,8/5] 连续；顺序侧 9 个有理格点 κ=3/2+q/80 | d 单位 | 静态 [已证]（`close/static_dual/`）；顺序 [严格双边界]（9 格点，`platform_cert.json`） |
| gap>0 严格证书 | κ=1.65: gap/c≥1.1e-4；κ=1.70: gap/c≥2.8e-4 | d 单位 | 严格（`gap_cert.json`） |
| **κ*（gap 首次转正）** | **1.60 ≤ κ* ≤ 1.65；5/3 不是 κ*** | — | **已证严格括号**（1.62/1.625 尝试后仍未闭合） |
| 平台公式连续区间 | 静态侧 [3/2,8/5] 已证；顺序侧 [3/2, κ_p] 未证；κ_p∈(1.60,1.65) 疑似 =κ* | — | 部分闭合 |

**与基线的差异**：基线（unlabeled-judge-minimax）研究无标签聚合的 minimax；本实验把「有限真值审计」做成两步决策游戏，给出静态与顺序两类信息结构的精确极小极大值、静态值的代数次数、以及参数 (a,c) 的切换边界严格括号。两者共享同一套「有限世界混合下界 + 多项式上界证书」的工具链。

**证伪记录**：κ*=5/3 与「平台公式延至 1.64」的旧拟合被严格否定——κ=1.65<5/3 已证 gap>0（P7），故 κ*≤1.65<5/3；κ=1.70 处静态下界 L_s/c=0.34750 与顺序 B&B 上界 U_q/c≤0.34722 严格分离。

## 失败尝试与边界

- **粗网格 + SLSQP 会低估 sup**（曾把 sup 低估 ~0.03）：早期 κ 扫描的静态上界不可信，已废弃并改用 Bernstein B&B 证书；数值结果仅作探针。
- **切平面 LP 的裁剪导致 resultant 偏差**：`minpoly_lll.py` 的 LLL 整数关系扫描把 9 次关系误判为 4 次伪关系（系数过大），改为精确消元路线。
- **静态 LP 对偶退化**：单世界下界为 0，必须手工做轨道混合（结构见下条）。
- **κ=1.625 的顺序 B&B 盒数爆炸**（12 万盒仍有开盒，最紧叶 0.048386 acc < L_s 0.048428 acc 但未闭合）；κ=1.62 同样未闭合（chamber 感知 + 1/2 平面剖分 B&B 跑满 120001 盒，最紧叶 worst/c=0.23389 vs L_s/c=0.23394，margin 仅 1.05e-5 acc，`close/switch2/bnb_a.json`）；κ=1.625 策略侧不足（float sup/c=0.2480 > L_s/c=0.24214）：故 κ* 上界只能取 1.65。
- **静态 LP 对偶退化的结构已查明**（`close/static_dual/RESULT.md`）：κ=2 显式支撑族 = 3 个排列世界 (1,p,p) 权 (1−t)/3 + (q,q,q) 权 t，下界 L≈0.0957432356（差 3.44e-9）；单行悔损零坐标 + 一致类冗余 + S3 对称使对偶支撑塌缩。
- **区间 Newton 不收缩**（N 半径 ≈1.0005–1.0023·X 半径）：改用 Krawczyk 算子（‖I−YJ(X)‖∞≈0.0012–0.0023）闭合存在性。
- **未闭合（与 PAPER §6 同一版五条）**：(1) κ* 更紧上界（1.62/1.625 未闭合）；(2) 平台公式静态侧 [3/2,8/5] 已证、顺序侧连续区间未证，κ_p=κ* 未证；(3) 静态 LP 对偶退化的一般 κ 解析族；(4) 运行时全局根隔离**已闭合**（`[0,1]^3` 区间 B&B 隔离出 4 个立方体内驻点，簇盒两两不交、无开盒，证书见 `close/stat_cert/stat_cert.json`；带负坐标的立方体外根在搜索盒外，未对盒外重做隔离）；(5) 3 参顺序族**已闭合**（`close/stat_cert3/`）：固定有理策略 mA=36883/10^6、nB=11963/20000、w=8037/20000（v=0），sup ≤ 0.0826226687（≥ float sup 0.0826226664），D 域 0.0826233741、整立方体 0.0826245458，全局根隔离 4 根、不交、0 开盒；未闭合部分为参数空间 `(mA,nB,w)` 本身未做区间认证、未给独立下界，立方体外根在搜索盒外未重做隔离。详见 `REPRODUCE.md`；前作/竞品对照见 `LITERATURE.md`。
- 不能推出的结论：不能由 κ=1.625 的数值正 gap 断言其严格性；不能由 mod p 不可约省掉 Gauss 引理的论证。

## 交接

- **复核者优先查**：`static/cert_static.json`、`seq/cert_seq.json` 的 lower 世界/权（是否在 D 内、和是否为 1）与 upper 盒数；`close/stat_cert/stat_cert.py` 的 Krawczyk 包含与 Hessian 主子式；`close/switch2/gap_cert.json` 的 margin；`close/minpoly/verify_all.py` 的整除关系 `m_V | T`。
- **下一项最有价值的检验**：把 κ* 上界从 1.65 收到 1.625 以内（需 LP 一般行为策略 z 直接构造多项式上界，或更细的策略族）；平台公式**顺序侧**在 [3/2,κ_p] 的解析下界定理（静态侧已证到 8/5）。
- 目录：`static/`（静态证书与报告）、`seq/`（顺序证书与报告）、`switch/`（早期切换报告）、`close/minpoly/`（极小多项式）、`close/seq_ub2/`（顺序上下界）、`close/stat_cert/`（驻点解析认证）、`close/stat_cert3/`（3 参族证书）、`close/switch2/`（切换边界与平台点）、`close/static_dual/`（静态对偶世界族与平台定理）、`PAPER.md`（主稿 v3）、`REPRODUCE.md`、`LITERATURE.md`、`MODEL.md`、`CONCLUSION.md`。
- 共享文件（首页、项目索引、书目）由整合者另行更新；未开 PR，仅 fork 分支。