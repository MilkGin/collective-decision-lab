# REPRODUCE — 方向 06「有限真值审计与最优顺序决策」复现说明

所有命令在**本实验根目录**（仓库内 `ideas/06/experiments/MilkGin/sequential-audit/`）下运行。
脚本的路径都用 `__file__` 推出实验根（`_ROOT`），不含本机绝对路径。

```powershell
$env:OMP_NUM_THREADS=4
python 脚本路径   # Windows 下直接 python，无网络依赖
```

## 0 环境

| 依赖 | 版本 | 用在 |
|---|---|---|
| Python | 3.12.x | 全部 |
| 标准库 + `fractions.Fraction` | — | 所有**严格证书**脚本（不需要任何第三方包） |
| numpy / scipy | 运行环境实测可用 | 数值探针与 B&B 的运行代码（`gap_cert.py`、`probe_numerics.py`、`cutplane_*.py`） |
| sympy | 1.14.0 | 仅 `close/minpoly/verify_all.py`（与 `step8_factor_r1.py`）的 QQ 因式分解 |

## 1 严格复核（一条龙，应全部 ALL PASS）

| # | 命令 | 证明什么 | 依赖 | 耗时 | 期望输出（末行） | 落盘 |
|---|---|---|---|---|---|---|
| 1 | `python static\certify_static.py` | V_static∈[0.0957432356, 0.0957434]（下界 4 有理世界 + 上界 Bernstein 749 盒） | 标准库 | ~3 s | `ALL PASS: static certificate verified.` | 读 `static\cert_static.json` |
| 2 | `python seq\certify_seq.py` | V_seq∈[0.08262261563, 0.08262339847]，U_cube；L 对偶世界 | 标准库 | ~13 s | `ALL PASS in 12.9s` | 读 `seq\cert_seq.json` |
| 3 | `python close\minpoly\verify_all.py` | V_static 极小多项式 9 次：消元链重建、`m_V | T`、mod 7/19 不可约 | sympy 1.14 | ~2 s | 逐项 `True`，退出码 0 | 读 `close\minpoly\minpoly_V.json` |
| 4 | `python close\stat_cert\stat_cert.py` | 顺序策略驻点盒：Krawczyk 存在 + Hessian 负定唯一 + 盒内上界 0.0826226916 | 标准库 | ~13 s | `written stat_cert.json` | 写 `close\stat_cert\stat_cert.json` |
| 4b | `python close\stat_cert3\stat_cert3.py` | 3 参族驻点盒：Krawczyk 存在 + Hessian 负定唯一 + 盒内上界 0.0826226687 + 全局根隔离 4 根 | 标准库 | ~35 s | `written stat_cert3.json` | 写 `close\stat_cert3\stat_cert3.json` |
| 5 | `python close\switch2\platform_cert.py` | 平台点 F_s=F_q=2κ−3（顺序侧 9 个有理格点 κ=3/2+q/80，q=0..8，t=1/3） | 标准库 | ~1 s | `platform_cert.json written` | 写 `close\switch2\platform_cert.json` |
| 5b | `python close\switch2\platform_fine.py` | 更细格点扫描与相等轨迹（`platform_eq_locus.json`） | 标准库 | ~6 s | 逐点 `EQUAL k=…` + `locus:` | 写 `close\switch2\platform_eq_locus.json` |
| 5c | `python close\static_dual\static_dual.py` | 静态对偶世界族（κ=2：3 排列世界+(q,q,q)，L≈0.0957432356）+ 定理 **V_static(κ)=c(2κ−3)，κ∈[3/2, 8/5]**（960 策略/83 间隙多项式非负） | 标准库 + sympy（核间隙多项式） | ~20 s | `[theorem] gaps nonneg=True …`，`dual_cert.json written` | 写 `close\static_dual\dual_cert.json` |
| 6 | `python close\switch2\finalize_certs.py` | gap>0 严格证书汇总（κ=1.65：gap/c≥1.1e-4；κ=1.70：≥2.8e-4） | 标准库 | ~1 s | `gap_cert.json written` | 写 `close\switch2\gap_cert.json` |
| 7 | `python close\switch2\gap_cert.py 1.65` | 复跑 κ=1.65 的顺序 B&B 上界（2704 盒，margin 2.2e-5 acc） | numpy/scipy | ~20 s | `B&B ok=True boxes=2704 …` | 覆盖 `gap_cert.json`（**随后须重跑 #6 恢复汇总格式**） |
| 8 | `python close\switch2\lb_sweep.py` | κ 扫描的精确 Fraction 下界（静态枚举 + 顺序反向归纳） | 标准库 | ~2 s | 各 κ 的 `Ls/c, Lq/c, Ls−Lq` | 屏幕输出 |

> 说明：`gap_cert.py` 的入参是**小数**（如 `1.65`、`1.7`），分数形式（`33/20`）会因 `Fraction("33","20")` 报 TypeError（已知小 bug，见 PAPER 未闭合项外的记录）。

## 2 数值探针（非证书，用于探索/定位，结果可能低估 sup）

| 命令 | 作用 | 耗时 |
|---|---|---|
| `python close\switch2\probe_numerics.py 1.6 1.625 1.7` | κ 数值扫描：LP 下界 + 网格/SLSQP 上界近似 | 每点数十秒到分钟 |
| `python close\switch2\diag.py 1.6` | 切平面 LP 的诊断 + 对偶提取 | 分钟级 |
| `python close\switch2\lb_search.py` | 精确下界搜索（轨道混合枚举） | 秒级 |
| `python seq\cutplane_seq.py` / `python seq\cont_cut.py` | 顺序 165 维切平面 LP（产生 `cutplane_W.npy` / `cutplane_z.npy`） | 分钟到小时级 |
| `python static\cutplane_static.py` / `python cutplane_static.py` | 静态切平面 LP | 分钟级 |
| `python close\seq_ub2\probe_strat.py` 等 | 顺序策略族 float 优化（找 (m,n)） | 分钟级 |

## 3 落盘数据（复核者优先看）

- `static\cert_static.json`：`lower`（4 个有理世界 + 权重 + value）、`upper`（策略 + Bernstein B&B 盒数）。
- `seq\cert_seq.json`：`lower`（14 个有理世界 + 权重 + 287 位分子 value）、`upper`（D 域，1035 盒）、`upper_cube`（整立方体，913 盒）。
- `close\minpoly\minpoly_V.json` / `minpoly_V.txt`：9 次极小多项式系数（低次→高次）。
- `close\stat_cert\stat_cert.json`：驻点盒（半宽 1e-4、外向舍入 10^6）、Krawczyk 检验、Hessian 主子式、盒内 Bernstein 上界。
- `close\stat_cert3\stat_cert3.json`：3 参族（mA=36883/10^6、nB=11963/20000、w=8037/20000，v=0）驻点盒、Krawczyk 检验、Hessian 主子式、盒内 Bernstein 上界、全局根隔离（4 根、不交、0 开盒）。
- `close\switch2\platform_cert.json`：9 个平台格点的世界、权重、`Ls_acc=Lq_acc=2κ−3`，`rule=(0,0,0)`（MAJ）。
- `close\switch2\gap_cert.json`：κ=1.65、1.70 的 L_s、B&B worst、盒数、margin；`platform_eq_locus.json`：更细格点相等轨迹。
- `close\static_dual\dual_cert.json`：静态对偶世界/权重/值、最优响应、上界策略、κ 扫描、定理间隙核验（附 `close\static_dual\RESULT.md`）。
- `close\switch2\bnb_a.json`：κ=1.62 的 chamber 感知 B&B 记录（120001 盒，未闭合，仅数值）。
- `close\switch2\exact_lower.json`、`probe_results.json`、`diag_results.json`：下界与数值探针记录。

## 4 已知小坑

- `close\switch2\gap_cert.py` 传分数入参会报 TypeError：用小数（`1.65`）。
- 运行 `gap_cert.py` 会覆盖 `close\switch2\gap_cert.json`（原始报告格式），需再跑 `finalize_certs.py` 恢复汇总格式。
- 重跑 `stat_cert.py` / `stat_cert3.py` 会重写各自 `stat_cert.json` / `stat_cert3.json`（内容确定性）。
- `probe_numerics.py` 的 sup 是网格/SLSQP 近似，可能**低估**，不是证书；结论以证书文件为准。

## 5 R5–R9 严格证书复算入口

均在实验根目录运行（`$env:OMP_NUM_THREADS=4`；Windows 用 `python`）；每轮顶层有 `RESULT.md` 汇总，分方向目录各有 `RESULT.md`。下表为实测入口（exit 0 表示末行/PASS 行通过）：

| 轮 | 命令 | 证明什么 | 依赖 | 实测耗时 | 期望 |
|---|---|---|---|---|---|
| R5 | `python close\round5\platform_end\check_platform_end.py` | 平台区间 [3/2,1+h*]、平台终点、静态 ψ 窗口 [1+h*,h_q] | 标准库+sympy | ≈14 s | 4 行 PASS |
| R5 | `python close\round5\window_static_ext.py` | 静态 960 策略 E−ψ≥0 于 [LO,HI]⊇[h*,h_q] | 标准库 | ≈2 s | PASS |
| R5 | `python close\round5\window_seq_ext.py` | 顺序 6912 策略 gap'≥0 于 [LO,HI] | 标准库 | 十几秒 | PASS |
| R5 | `python close\round5\seq_gap\window_zero_gap.py` | 顺序侧窗口 + h_q 机制 | 标准库 | 秒级 | PASS |
| R5 | `python close\round5\seq_gap\cert_gap2.py` | κ=1.64 gap>0 证书（历史） | 标准库 | ≈90 s | PASS |
| R5 | `python close\round5\static_dual_general_k.py` | 4 个一般 κ 有理先验精确下界 | 标准库 | 秒级 | PASS |
| R6 | `python close\round6\kstar_struct\mechanism.py` | h_q 机制（6 条 σ_adapt，G(h)） | sympy | 秒级 | PASS |
| R6 | `python close\round6\static_window\check_static_window.py` | 静态 ψ 窗口先验证书 [h*,2/3] | 标准库 | 秒级 | PASS |
| R7 | `python close\round7\kstar_struct\check_local_kstar.py` | κ*=1+h_q（ε0=1/100，gap_F≥(35/4374)Δ²，27 项） | 标准库 | ≈1–2 min | ALL PASS，exit 0 |
| R7 | `python close\round7\static_window\check.py` | 静态窗口 1.70/1.75/1.80/2 点证书 | 标准库 | 分钟级 | PASS |
| R7 | `python close\round7\static_window\indep_check_interval.py` | 1.70/1.75/1.80 独立区间复核 | 标准库 | ≈1 min | PASS |
| R7 | `python close\round7\static_dual_analytic\check_r7.py` | 18 个有理 κ 对偶下界 + KKT 残差 | 标准库+sympy | 秒到分钟 | PASS |
| R7 | `python close\round7\vseq_algebra\vseq_algebra.py` | V_seq KKT 6 元系统与数值解 | sympy+numpy | ≈34 s | exit 0 |
| R8 | `python close\round8\static_window\check_r8b.py` | 6 设计证书 1.674/1.675/1.68 | 标准库 | 分钟级 | exit 0，3 STRICT |
| R8 | `python close\round8\lead_check\indep_check_r8.py` | 1.674 独立复核（自写多项式 + Fraction B&B） | 标准库+numpy | ≈2 min | 叶子界一致 |
| R8 | `python close\round8\static_dual_analytic\check_r8.py` | R8 对偶点盒 Krawczyk/E−L 采样 | 标准库 | 分钟级 | exit 0 |
| R8 | `python close\round8\kstar_struct\check_r8_tight.py` | R8 c_proof=0.028492 | 标准库 | 分钟级 | ALL PASS |
| R8 | `python close\round8\vseq_algebra\vseq_r8.py` | R8 V_seq 消元链（t/s 43 次候选） | sympy | ≈5 s | exit 0 |
| R9 | `python close\round9\static_window\check_r9.py` | 静态窗口 1.669/1.670/1.672/1.674/1.675/1.68 六点 STRICT | 标准库 | 秒到分钟 | 6 PASS / 0 OPEN，exit 0 |
| R9 | `python close\round9\static_window\validate_env.py` | 包络安全校验（随机盒网格对账，最薄余量 3.12e-3） | 标准库 | 秒级 | PASS |
| R9 | `python close\round9\static_dual_analytic\check_r9.py` | 对偶连续段 [1.82,2.00] + 单点 1.72 + 切换点状态（`--recompute` 复算） | 标准库+numpy/scipy | 回放秒级；复算分钟级 | 5 PASS / 3 OPEN，exit 0 |
| R9 | `python close\round9\kstar_struct\check_r9_tight.py` | c_proof=0.118510（ε0=1/100）、0.109881（ε0=1/50） | 标准库 | ≈10 s | ALL PASS，exit 0 |
| R9 | `python close\round9\vseq_algebra\vseq_r9.py` | t*/s* 43 次不可约 + V 消元链状态 | sympy | ≈270 s | exit 0 |
| R9 | `python close\round9\vseq_algebra\check_r9.py` | xA 48 次二元因子复核 | sympy | ≈27 s | exit 0 |
| R9 | `python close\round9\lead_check\lead_cross_r9.py` | 细网格数值交叉定位（仅数值） | numpy/scipy | 分钟级 | 数值扫描 |
| 数值 | `python close\round9\static_window\opt_weights.py` | LP 权重寻优 + 有理化（候选，不进证书） | numpy/scipy | 分钟级 | 输出候选 |
| 数值 | `python close\round9\static_window\cross_kkt.py` | 交叉扫描 + 固定计划一元三次 | sympy | 秒级 | 写 cross_kkt.json |

**R5–R9 落盘证书（复核者优先看）**：

- `close\round5\platform_end\`：`platform_end.json`、`block{1,2,3}_*.json`、`RESULT.md`；`close\round5\window_static_ext.json`、`window_seq_ext.json`。
- `close\round7\kstar_struct\check_local_kstar.json`（27 项）、`close\round7\static_dual_analytic\cert_points.json`。
- `close\round8\static_window\r8gen.json`、`close\round8\static_dual_analytic\krawczyk_coverage.json`、`cert_e.json`、`switch.json`。
- `close\round9\static_window\cert_r9.json`（6 点 STRICT，含 wd/wp/U/ψ/margin/分裂）、`opt_weights_r9.json`、`cross_kkt.json`。
- `close\round9\static_dual_analytic\cert_interval.json`（[1.82,2.00] 连续段，`L0_min` 精确有理）、`switch_r9.json`。
- `close\round9\kstar_struct\check_r9_tight.json`（D_U、L_M、L_uv、α*、c_proof、ε0=1/100 与 1/50 两套）。
- `close\round9\vseq_algebra\vseq_r9.json`、`Pt_43_coeffs.txt`、`Ps_43_coeffs.txt`、`xA48_bivariate.txt`。
- `close\round9\RESULT.md`（R9 总报告）、`close\round9\draft\PAPER_ADDENDUM_R9.md`（可并入正文的定理化草稿）。

**R5–R9 已知小坑**：

- R5–R9 目录下的 `.log`（`round5\static_game_162.log`、`round8\lead_check\kink_lp.log`、`round9\vseq_algebra\r9_run.log`）与 `round7\vseq_algebra\pool_best.npy`（2.4 MB 数值池缓存）是运行副产物，**未纳入提交**；不影响任何证书。
- `vseq_r9.py` 全链约 270 s；中间结果落 json 后 `check_r9.py` 可单独复核 xA 48 因子（≈27 s）。
- 严格证书链均无浮点（Fraction / 整数区间）；任何 `probe_*.py`、`opt_weights.py`、`kink_lp.py`、`lead_cross_r9.py` 仅数值探针，不进证书。
- `round9\static_window\check_r9.py` 的一行 PASS/OPEN 输出中 `κ=1.67` 等价 1.670；`wd/wp` 是每支权重（3wd+3wp=1）。
