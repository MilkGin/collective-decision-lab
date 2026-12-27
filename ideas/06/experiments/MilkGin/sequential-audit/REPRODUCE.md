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
