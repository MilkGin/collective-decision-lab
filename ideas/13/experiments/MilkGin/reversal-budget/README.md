# 13 · MilkGin · reversal-budget

## 概述

基于 PR #12（`unbounded-reversals`）引理 3 的「反转预算」实验：缺 k 条边实现 m 次反转的最小成本、k≤12 精确表、实分圆平移族下界 `r(k) ≥ 0.69 ln k`、k=13/14 系数空间枚举。

- **方向 / 账号 / 短名**：13 · MilkGin · reversal-budget
- **基线版本**：upstream/main `d85f6fa914545693bbd8f466f274854cf4f79c13`
- **前作**：PR #12 [`unbounded-reversals`](../unbounded-reversals/REPORT.md) 引理 3；PR #7 [`adjacent-edge-shocks`](../../raederhans/adjacent-edge-shocks/REPORT.md)
- **口径与结论**：最新结论以 `REPORT-round2.md` 为准；`REPORT.md` §3.3 的旧猜想 `Θ(log k/log log k)` 已被实分圆平移族推翻。
- **运行环境**：Windows，Python 3.12 标准库（`fractions.Fraction` 精确判号；无 numpy/sympy/浮点）。复跑前 `$env:OMP_NUM_THREADS="4"`，单进程。

## 文件清单

### 根目录

| 文件 | 作用 | 落盘产物 |
|---|---|---|
| `REPORT.md` | 第一轮报告：一周门 k≤12、引理 3 成本恒等式、下界族（旧猜想已被 round2 取代，见头部标注） | — |
| `REPORT-round2.md` | **当前结论**：实分圆平移族反例、新下界 `0.69 ln k`、k=13 完整 / k=14 99.89% 枚举、上界工具评估 | — |
| `selftest.py` | 11 个已知多项式判号自检（复跑入口先跑它） | — |
| `r_k_enum.py` | 2k 的 graphical 分拆（Erdős–Gallai）+ `Q_F` + 有理 Sturm 链，测 sw1 | `r_k_table.csv`、`r_k_detail.json` |
| `r_k_valid.py` | 主结果脚本：修正口径（α=L_min 下界），sw1 / sb / swL / M4v | `r_k_valid.json` |
| `r_k_extra.py` | 未修正口径历史对照（sw0 / sb / M4 朴素版），保留作证据，不与 `r_k_valid.json` 混用 | `r_k_extra.csv`、`r_k_extra.json` |
| `r_k_summary.csv` | 由 `r_k_valid.json` 派生的静态汇总表（k, 度序列数, 无序对数, max sw1/sb/swL/M4v） | — |
| `step2_lemma3.py` | 引理 3 成本恒等式复核、下界族 P_m、k=12 见证、m=3 启发式改进 | `step2_lemma3.json`、`lower_bound.csv` |
| `step2_search.py` | 模拟退火启发式：找 m 次变号的最小 cost（非穷举，结果非确定） | `step2_search_m3.json`、`step2_search_m4.json` |
| `step2_lemma3.json` / `lower_bound.csv` | 第 2 步数据（显式多项式与度序列） | — |
| `check_cyclo_family.py` | 实分圆平移族 cost/sw1 主控对照（仅打印，不落盘） | — |
| `cyclo_graphical.py` | 压缩 EG 可图性验证（n=5..71，T=0） | `cyclo_graphical.csv` |
| `enum_v1_bound.py` | 早期 V(1) 探索占位脚本，主体未实现（打印 `placeholder`） | — |

### `upper-bound/`（上界引理严格化 / 反例 / 工具评估）

| 文件 | 作用 | 落盘产物 |
|---|---|---|
| `upper_bound_notes.md` | 上界引理现状、五条工具路线判定、文献清单 | — |
| `dp_count.py` | DP 精确计数：`P(1)=P′(1)=0`、cost≤C 的多项式个数 | `enum_count.csv`、`enum_count_exact.json` |
| `cyclo_family.py` | 实分圆平移族 n=5..71 核验（整数系数、P(1)=P′(1)=0、sw1、cost、k=cost/4） | `cyclo_family.csv`、`cyclo_family.json` |
| `wm_family.py` | V(1) 对照族 W_m（`V(1)=m`，sw1 仅 0/1） | `wm_family.json` |
| `tool_assessment.py` | 五条路线（ℓ1 启发式 / Mahler / 判别式分离 / 二项式变换 / Descartes）数值对照 | `tool_assessment.json` |
| `enum_search.py` | cost≤C 多项式 DFS 穷举 + Descartes 剪枝 + Sturm 求值（C≤40） | `enum_search.json`、`enum_search.csv` |
| `make_table.py` | 合并 DP 计数与枚举结果成总表 | `enum_table.csv` |

### `enum-cost/`（系数空间枚举 R(k)）

| 文件 | 作用 | 落盘产物 |
|---|---|---|
| `enum_cost.py` | DFS 系数空间枚举 + Descartes 快筛 + Sturm 精确 sw1 + EG 可图性判定 | 见下命令表 |
| `enum_k13_16_report.md` | k=13（完整枚举）、k=14（99.89%，超时中断）、k=11 可图性 gap 案例报告 | — |
| `compare_valid.csv` / `.json` | k≤12 的 R(k) vs r(k) 对照（含 k=11 gap 案例） | — |
| `crosscheck_subset.json` | k≤8 pair 穷举子集 6084 项交叉核对，0 问题 | — |
| `enum_results.csv` / `.json` | k=13、k=14 枚举结果（14 为中断暂定） | — |

### `independent-verify/`（独立复算材料，k≤8）

| 文件 | 作用 |
|---|---|
| `w5-verify.md` | 独立子代理复算报告：度序列数、max sw1/M4v、三见证核验逐项一致 |
| `w5_verify.py` | 独立实现的 EG/HH 双判定 + Sturm 判根主复算脚本 |
| `w5_crosscheck.py` | Sturm vs 有理网格变号法交叉校验（6084 对） |
| `w5_rootloc.py` | (0,1) 内根位置定位，对照 L_min≈0.97479756 判断 swL |

## 复算命令表

Python 解释器：`C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe`；工作目录为本实验根目录。下表「本次复跑」列为本轮打包时实际执行并记录 exit code / 耗时 / 输出尾部。

| 命令 | 依赖 | 本次复跑 | 耗时 | 期望输出 / 校验点 | 落盘文件 |
|---|---|---|---|---|---|
| `python selftest.py` | 标准库 | 是 | 0.17 s | 11 项全 OK，末行 `self-test OK` | — |
| `python step2_lemma3.py` | 标准库 | 是 | 3.28 s | 下界族 cost 16/76/428/2808/21096；k=12 见证 cost 48；m=3 启发式 cost 144 T=16 k=44；末行 `wrote step2_lemma3.json, lower_bound.csv` | `step2_lemma3.json`、`lower_bound.csv` |
| `python check_cyclo_family.py` | 标准库 | 是 | 0.41 s | n=5..37 打印 sw1/cost/cost^(1/m)，仅对照不落盘 | — |
| `python cyclo_graphical.py` | 标准库 | 是 | 0.19 s | n=5..71 两边 EG 全 True（T=0），末行 `wrote …cyclo_graphical.csv` | `cyclo_graphical.csv` |
| `python upper-bound\dp_count.py` | 标准库 | 是 | 0.46 s | signed 18/290/2868/20782/125174/655386/3049332/12949090 | `enum_count.csv`、`enum_count_exact.json` |
| `python upper-bound\cyclo_family.py` | 标准库 | 是 | 9.39 s | 32 行；n=71 cost≈6.266e21，cost^(1/m)=4.195；P1=Pd1=0；k 恒为整数 | `cyclo_family.csv`、`cyclo_family.json` |
| `python upper-bound\wm_family.py` | 标准库 | 是 | 0.15 s | cost 16/48/128/320/768/1792/4096/9216；sw1 1/0/1/0/1/0/1/0 | `wm_family.json` |
| `python upper-bound\tool_assessment.py` | 标准库 | 是 | 5.08 s | (i) m=1/2/3 最小 ℓ1=2/4/8；自然族 H(Q)=1/3/11/50；启发式 m=3 H(Q)=78 | `tool_assessment.json` |
| `python upper-bound\make_table.py` | 标准库 | 是 | 0.14 s | 打印合并总表，C=48/56/64 标「未枚举」 | `enum_table.csv` |
| `python upper-bound\enum_search.py --Cs 8 16 24 32` | 标准库 | 是（仅 C≤32） | 23.12 s | generated 8/135/1384/10226，max_sw1=0/1/1/1；C=40 原约 350 s，本轮未复跑 | `enum_search.json`、`enum_search.csv`（注：C=40 行为入库证据，未被本次覆盖） |
| `python enum-cost\enum_cost.py --selftest` | 标准库 | 是 | 0.17 s | 三见证 sw1=1/2/0；约束 Σd c_d=0、P(1)=0 全 OK | — |
| `python enum-cost\enum_cost.py --crosscheck` | 标准库 | 是 | 1.58 s | `crosscheck: checked=6084 problems=0` | `crosscheck_subset.json` |
| `python enum-cost\enum_cost.py --compare --kmax 8` | 标准库 | 是（仅 k≤8） | 3.38 s | k=1..8 R=r 全 gap=0；k=9..12 本轮未复跑（原 k=12 171.5 s） | `compare_valid.json`、`compare_valid.csv`（k≤12 行为入库证据） |
| `python enum-cost\enum_cost.py --run 13,14 --time-budget 900` | 标准库 | **未复跑** | — | k=13 完整枚举 482.1 s；k=14 跑到 99.89% 被 1140.2 s 墙钟截断；纯 Python DFS 长耗时 | `enum_results.json`、`enum_results.csv` |
| `python r_k_valid.py --kmax 8` | 标准库 | 是（仅 k≤8） | 3.87 s | sw1 0/0/0/1/1/1/1/1，M4v 0/0/1/1/1/1/1/1，swL 全 0；kmax=12 原 392.5 s，本轮未复跑 | `r_k_valid.json`（k≤12 行为入库证据） |
| `python r_k_enum.py --kmax 8` | 标准库 | 是 | 1.50 s | 无序对 1/3/15/45/153/496/1485/4095，max sw1 与表一致 | `r_k_table.csv`、`r_k_detail.json` |
| `python r_k_extra.py --kmax 8` | 标准库 | 是 | 2.99 s | M4 0/0/1/2/2/2/2/3（历史对照口径） | `r_k_extra.csv`、`r_k_extra.json` |
| `python step2_search.py --m 3 --secs 5 --seed 11` | 标准库 | 是（冒烟） | 5.17 s | 退火非确定，5 s 内未找到 m=3 见证（`min_cost: null`）；不代表证据文件结论 | `step2_search_m3.json`（入库证据未被覆盖） |
| `python enum_v1_bound.py` | 标准库 | 是 | 0.14 s | 占位脚本，打印 `placeholder` | — |
| `python independent-verify\w5_verify.py` | 标准库 | 是 | 1.78 s | 度序列数 1/2/5/9/17/31/54/90 一致；三见证 sw1/sb 核验通过 | — |
| `python independent-verify\w5_crosscheck.py` | 标准库 | 是 | 75.43 s | `交叉校验完成：6084 对，不一致 0 对` | — |
| `python independent-verify\w5_rootloc.py` | 标准库 | 是 | 5.82 s | (0,1) 最大根 ≈0.93346 < L_min≈0.97479756，swL=0 | — |

## 复算注意事项

1. 脚本读写路径全部由 `__file__` 推出（`HERE = Path(__file__).resolve().parent`），不依赖工作目录；`enum-cost/` 脚本经 `PARENT = HERE.parent` 复用根目录 `r_k_enum.py`。
2. 重跑会覆盖同名 csv/json；上表标注「入库证据」的文件在打包复跑后已按源目录哈希还原，未被本次部分复跑的短结果替换。
3. 长耗时 / 探索性脚本（`enum_cost.py --run 13,14`、`enum_search.py --Cs 40`、`r_k_valid.py --kmax 12`、`step2_search.py` 完整退火）本轮未执行；入库的对应数据来自原始运行，报告中已注明耗时与中断状态。
4. 口径提醒：`R(k)` 是放松可图性后的上界口径，不等于 `r(k)`；k=11 的 R=2 是可图性 gap 造成的伪值。
