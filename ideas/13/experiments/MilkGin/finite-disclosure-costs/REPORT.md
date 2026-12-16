# [13] 有限规模披露成本：摘要已知与从头发送

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 13 / MilkGin / finite-disclosure-costs |
| 类型和进度 | 计算补充与复算（描述性，无新证明）；已完成 |
| 关联任务 | `ideas/13/README.md`「下一项检验」计算部分：补充有限规模精确位数，分别计算摘要已知和从头发送的成本 |
| 基线版本 | `10a4febae71ed4ba36f1929ba018a2268f3c3512` |
| builds_on | `study/theory13/verify.py`（定义与精确色数实现）、`study/theory13/small.csv`（936 行存档）、`study/theory13/bounds.py`（构造界）、`study/decision13/`、`study/field13/` |
| 工具与分工 | Python 3.12 标准库；`costs.py`、`summarize.py` 由 MilkGin 编写与运行 |

事前计划：`PLAN.md`，提交 `47fae523237c53526df75badd08d00b717611123`。

## 假设与判据

参数网格与 `small.csv` 相同：path / cycle / comb，n=5..14（加餐 n=15），r=1..3 且 `2r+1<n`，p∈{3/10, 1/2, 4/5}，ε∈{0, 1/100, 3/100, 1/10}。

每个参数组合定义：`layouts = 2^n − 1`；`summaries` 为摘要类数；`curves` 为不同覆盖向量总数；`S_bits=ceil(log2 summaries)`；`C_bits=ceil(log2 curves)`；`L_bits=ceil(log2 layouts)=n`；`B_eps` 为摘要已知时最坏附加位数（每个摘要类按距离 `>2ε` 建不相容图求精确色数，取最大后取 `ceil(log2)`）；`two_stage = S_bits + B_eps`。`save_vs_curve = C_bits − two_stage`，`save_vs_layout = L_bits − two_stage`（正数表示两阶段更省）。构造界取 `bounds.budget(n, 2r, p, ε, family)` 的 `lower_bits/upper_bits`。

预注册问题 Q1–Q4 见 `PLAN.md`；成功判据为 936 行 `B_eps` 与 `small.csv` 的 `worst_bits` 逐行一致。

## 方法与复算

从仓库根目录运行：

```bash
python ideas/13/experiments/MilkGin/finite-disclosure-costs/costs.py --min-n 5 --max-n 15 \
  --out ideas/13/experiments/MilkGin/finite-disclosure-costs/costs.csv
python ideas/13/experiments/MilkGin/finite-disclosure-costs/summarize.py
python lab.py replay theory13 --out runs/13-baseline   # 约 75 秒，核对基线
```

`costs.py` 只 import `study/theory13/verify.py` 与 `bounds.py` 的定义函数（不改共享文件），用精确整数运算重算每行；输出 `costs.csv`。本机耗时：n=5..14 约 50 秒，n=15 约 52 秒，n=5..15 合计 2 分 33 秒。与存档 `small.csv` 比对 936 行（`worst_bits`、`worst_messages`、`summaries`、`curves`、`layouts`）**0 处不一致**。`summarize.py` 从 `costs.csv` 复算本报告的全部汇总数字。

## 结果与差异

### Q1 表结构

`costs.csv` 共 **1044 行** = n≤14 的 936 行 + n=15 的 108 行（每族 348 行，每档 ε 261 行）。抽样（r=1, p=4/5）：

| n | 图族 | ε | S_bits | C_bits | L_bits | B_eps | two_stage | 构造界 |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 14 | path | 0 | 10 | 11 | 14 | 4 | 14 | — |
| 14 | path | 3/100 | 10 | 11 | 14 | 2 | 12 | 0–24 |
| 14 | cycle | 0 | 8 | 8 | 14 | 3 | 11 | — |
| 14 | cycle | 3/100 | 8 | 8 | 14 | 1 | 9 | 0–17 |
| 14 | comb | 0 | 10 | 11 | 14 | 4 | 14 | — |
| 14 | comb | 3/100 | 10 | 11 | 14 | 2 | 12 | 0–24 |
| 15 | path | 0 | 11 | 12 | 15 | 5 | 16 | — |
| 15 | path | 3/100 | 11 | 12 | 15 | 2 | 13 | 0–26 |
| 15 | cycle | 0 | 8 | 9 | 15 | 3 | 11 | — |
| 15 | cycle | 3/100 | 8 | 9 | 15 | 2 | 10 | 0–18 |
| 15 | comb | 0 | 11 | 12 | 15 | 5 | 16 | — |
| 15 | comb | 3/100 | 11 | 12 | 15 | 2 | 13 | 0–26 |

### Q2 两阶段 vs 从头发送

- 摘要位数与曲线位数：`S==C` 852 行、`S<C` 192 行、`S>C` 0 行（摘要索引从不比曲线编码更贵）。
- 两阶段 vs 曲线编码：`<` 99 行、`=` 747 行、`>` 198 行；`save_vs_curve` 范围 −4 到 +1。
- 两阶段 vs 布局编码：`<` 560 行、`=` 399 行、`>` 85 行；`save_vs_layout` 范围 −2 到 +7。
- 按图族 × ε（n≤14，每格 78 行；`<`/`=`/`>` 为 `two_stage` 相对曲线 / 相对布局）：

| 图族 | ε | vs 曲线 | vs 布局 |
|---|---|---:|---:|
| path | 0 | 0 / 48 / 30 | 0 / 51 / 27 |
| path | 1/100 | 6 / 55 / 17 | 18 / 51 / 9 |
| path | 3/100 | 9 / 59 / 10 | 27 / 50 / 1 |
| path | 1/10 | 13 / 64 / 1 | 36 / 42 / 0 |
| cycle | 0 | 0 / 48 / 30 | 78 / 0 / 0 |
| cycle | 1/100 | 1 / 61 / 16 | 78 / 0 / 0 |
| cycle | 3/100 | 2 / 70 / 6 | 78 / 0 / 0 |
| cycle | 1/10 | 3 / 75 / 0 | 78 / 0 / 0 |
| comb | 0 | 0 / 48 / 30 | 0 / 51 / 27 |
| comb | 1/100 | 6 / 56 / 16 | 21 / 50 / 7 |
| comb | 3/100 | 12 / 56 / 10 | 28 / 50 / 0 |
| comb | 1/10 | 15 / 63 / 0 | 36 / 42 / 0 |

要点：两阶段几乎从不比"直接发曲线"更省（最多省 1 位，99/1044 行），且 198 行更贵（最贵 4 位）；相对"直接发布局"两阶段在 560/1044 行更省（最多省 7 位），但 ε=0 时 path/comb 各有 27/78 行更贵（最多贵 2 位），cycle 的 78 行则全部更省。两阶段更省的行数随 ε 增大而增加（误差越松，附加消息越短）。

### Q3 构造界与精确值（ε>0，n≤14，702 行）

- 下界等于精确值：614 行（87.5%）；上界等于精确值：244 行（34.8%）；上下界同时夹紧：244 行（34.8%）。
- 界宽中位数 4 位，均值 5.42，最大 24；界宽 0 有 244 行、≤2 有 315 行、≥10 有 171 行。
- 按 ε：1/100（下界紧 178、上界紧 48、中位界宽 6、最大 24）；3/100（205 / 70 / 3 / 24）；1/10（231 / 126 / 0 / 23）。
- 按图族（各 234 行）：path 中位界宽 5、最大 24、下界紧 198、上界紧 81；cycle 3、17、212、82；comb 5、24、204、81。
- 核对 AGENTS.md 例子：path n=14, r=1, p=4/5, ε=3/100：精确 **2** 位（最坏消息数 4），构造界 **0–24** 位，S=10、C=11、L=14、two_stage=12，与 `small.csv` 和 AGENTS.md 描述一致。

### Q4 n=15 加餐（108 行，52 秒完成，未触发 15 分钟上限）

- 同参数下 `S_bits`、`C_bits`、`L_bits` 相对 n=14 均 +1；`B_eps(3/100)`：path 2（不变）、cycle 2（由 1 升到 2）、comb 2（不变）；`B_eps(0)`：path/comb 5（由 4 升到 5）、cycle 3（不变）。
- n=15 子集：两阶段 vs 曲线 `<` 32、`=` 44、`>` 32；vs 布局 `<` 82、`=` 12、`>` 14。
- n=15 的 ε>0 共 81 行：下界紧 63、上界紧 30、界宽中位数 3、最大 26、均值 7.95。

## 失败尝试与边界

- 没有失败的参数组合；Q4 未超时。n=15 的 path/comb 在 ε=0 时出现 `two_stage=16 > L_bits=15`，即两阶段反而比直接发布局多 1 位（如实保留）。
- **不是独立复核**：`B_eps` 重算复用了 `study/theory13/verify.py` 的定义函数和精确色数实现，未独立重写色数算法；与 `small.csv` 逐行一致只说明复跑一致，不构成 AGENTS.md 第 6 节意义上的独立复核。
- 成本口径为**固定长度确定性消息**：`S_bits` 是摘要索引的定长编码，`C_bits` 是不同覆盖向量数的 `ceil(log2)`，`L_bits` 是布局数的 `ceil(log2)`；不含随机化协议、变长编码、调查/计算成本，也不含对特定查询分布求平均的收益。
- 「从头发送」有两种操作化（曲线编码 `C_bits`、布局编码 `L_bits`），二者都报；`study/field13` 的 `side_free_optimal_bits` 基于轨道/不同值计数，与这里不是完全同一个量，论文中不可直接横向等同。
- 网格限制在 n≤15、r≤3、p∈{3/10,1/2,4/5}、ε∈{0,1/100,3/100,1/10}，不外推。理论侧（二阶项、度量熵文献对照）本次未做，仅引用 `study/review13/` 的既有核对。

## 交接

下一步最有价值的是：由另一位复核者用独立实现重算一小部分 `B_eps` 与 `curves`（不 import `verify.py`）；并把本表与 `study/decision13/exact_bits.csv`、`study/field13/certificates.csv` 的「摘要已知 / 从头发送」列并排成论文用统一表（注意口径差异）。若要在论文中主张「摘要索引 vs 曲线编码」的节省，优先引用 Q2 的分图族表并注明固定长度假设。维护者若要收录，需另行更新 `ideas/13/README.md` 的「下一项检验」与首页索引（本实验不改共享文件）。
