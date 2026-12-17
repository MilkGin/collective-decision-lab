# [13] 有限规模披露成本：摘要已知与从头发送

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 13 / MilkGin / finite-disclosure-costs |
| 类型和进度 | 计算补充与复算（描述性，无新证明）；已完成（含 n=16,17 扩展、跨设置统一表、独立实现复核 290 行、曲线位数补齐） |
| 关联任务 | `ideas/13/README.md`「下一项检验」计算部分：补充有限规模精确位数，分别计算摘要已知和从头发送的成本 |
| 基线版本 | 开始实验时为 `10a4febae71ed4ba36f1929ba018a2268f3c3512`；变基后挂在上游 main `e549c6dbd3f8bd7ae16e0c4ae4cbe55410c4cfb8` |
| builds_on | `study/theory13/verify.py`（定义与精确色数实现）、`study/theory13/small.csv`（936 行存档）、`study/theory13/bounds.py`（构造界）、`study/decision13/`、`study/field13/` |
| 工具与分工 | Python 3.12 标准库；`costs.py`、`summarize.py` 由 MilkGin 编写与运行 |

事前计划：`PLAN.md`，提交 `1fe35a34549bba27c46073e277e7cdbad0ab6c2d`（变基前原号 `47fae523`）。追加计划：`EXTENSION.md`，提交 `db33454badf6770cb06b0d907c013656e0bad509`（变基前原号 `e86713e`）。本节结果提交 `fccb2f8eeb04ca45f8bd899f9da7b120d49c7af6`、扩展结果提交 `ec7d653258008c9452b9875b2c23b9a1fecb2462`。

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

`costs.py` 只 import `study/theory13/verify.py` 与 `bounds.py` 的定义函数（不改共享文件），用精确整数运算重算每行；输出 `costs.csv`。本机耗时：n=5..14 约 50 秒，n=15 约 52 秒，n=5..15 合计 2 分 33 秒。与存档 `small.csv` 比对 936 行（`worst_bits`、`worst_messages`、`summaries`、`curves`、`layouts`）**0 处不一致**。`summarize.py` 从 `costs.csv` 复算本报告的全部汇总数字（前段只用 n≤15 子集，扩展段用 n=16,17）。

扩展复算：`costs.py --min-n 16 --max-n 16` 与 `--min-n 17 --max-n 17` 分别产出 n=16/17 行（`--no-check`），再并入 `costs.csv`（现 1260 行；也可直接 `--min-n 5 --max-n 17` 全量重跑，约 12 分钟）。`python ideas/13/experiments/MilkGin/finite-disclosure-costs/unify.py` 读取 `costs.csv`、`study/decision13/exact_bits.csv`、`study/field13/certificates.csv` 生成 `unified_costs.csv`（1138 行，逐行带 `source` 标注"本次算得 / 引用存档"）。

补充复算：`python ideas/13/experiments/MilkGin/finite-disclosure-costs/independent.py`（约 2 分 27 秒；不 import `study/`，独立重写摘要/覆盖向量/精确色数；输出 `independent_check.csv`，计划见 `INDEPENDENT.md`）；`python ideas/13/experiments/MilkGin/finite-disclosure-costs/curves_ext.py`（约 15 秒；输出 `curve_ext.csv`）；随后再跑 `unify.py` 把曲线位数并入 `unified_costs.csv`。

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

### 扩展 Q5–Q6（追加，见 `EXTENSION.md` 提交 `db33454`）

**Q5 n=16,17 扩展**（`costs.csv` 现 1260 行；n≤15 的 1044 行与前一阶段逐行一致）

- 耗时：n=16 共 1 分 45 秒（r=1 8.1s、r=2 34.5s、r=3 62.4s）；n=17 共 8 分 35 秒（r=1 25.3s、r=2 160.4s、r=3 329.0s）。n=18 按 n=16→17 约 4.9 倍增长预计超过 20 分钟上限，按 `EXTENSION.md` 停手规则未运行。
- n=16（108 行）：两阶段 vs 曲线 `<` 9、`=` 55、`>` 44；vs 布局 `<` 83、`=` 11、`>` 14。ε>0 共 81 行：下界紧 61、上界紧 30、界宽中位数 4、均值 8.51、最大 28。ε=0 的 27 行：vs 曲线全为 `>`；vs 布局 `<` 9、`=` 6、`>` 12。ε>0：vs 曲线 `<` 9、`=` 55、`>` 17；vs 布局 `<` 74、`=` 5、`>` 2。
- n=17（108 行）：两阶段 vs 曲线 `<` 14、`=` 50、`>` 44；vs 布局 `<` 83、`=` 9、`>` 16。ε>0 共 81 行：下界紧 60、上界紧 30、界宽中位数 4、均值 8.67、最大 29。ε=0：vs 曲线全为 `>`；vs 布局 `<` 9、`=` 6、`>` 12。ε>0：vs 曲线 `<` 14、`=` 50、`>` 17；vs 布局 `<` 74、`=` 3、`>` 4。
- 样本（r=1, p=4/5, ε=3/100）：n=16 path S=11 C=12 L=16 B=3 two=14 界 0–28；cycle S=9 C=9 L=16 B=2 two=11 界 0–20；comb S=11 C=12 L=16 B=2 two=13 界 0–28。n=17 path S=12 C=13 L=17 B=3 two=15 界 0–29；cycle S=9 C=10 L=17 B=2 two=11 界 0–21；comb S=12 C=13 L=17 B=2 two=14 界 0–29。
- 模式延续：每加 1 个 n，S、C、L 各 +1（样本）；界宽中位数保持 4、最大界宽 24→28→29；两阶段相对曲线仍几乎不省（ε=0 全为 `>`），相对布局在 ε>0 多数更省。

**Q6 跨设置统一表**（`unified_costs.csv` 1138 行：theory13 ε=0/1/100 各 315 行、decision13 ε=0/1/100 各 240 行、field13 ε=1/100 28 行；`source` 列区分"本次算得 / 引用存档"）

| 设置 | ε | 行数 | 两阶段 vs layout `<`/`=`/`>` | message_bits 均值/最大 | two_stage 均值 |
|---|---:|---:|---|---:|---:|
| theory13（三族） | 0 | 315 | 105 / 120 / 90 | 1.48 / 5 | 10.97 |
| theory13（三族） | 1/100 | 315 | 182 / 109 / 24 | 0.58 / 5 | 10.08 |
| decision13（60 树×4 摘要） | 0 | 240 | 80 / 55 / 105 | 1.90 / 8 | 12.54 |
| decision13（60 树×4 摘要） | 1/100 | 240 | 87 / 62 / 91 | 1.37 / 5 | 12.01 |
| field13（4 公开图×7 摘要） | 1/100 | 28 | 8 / 2 / 18 | 5.18 / 15 | 14.29 |

- 口径：theory13 的 layout_bits=n，有 curve_bits；decision13 的 layout_bits=ceil(log2 C(30,3))=12，`basebits` 为摘要类索引位数、`exact_bits`/`bits_e01` 为 ε=0 / ε=0.01 附加位数，`curve_bits` 由 `curve_ext.py` 补算（60 棵树、p=3/4 全期限、4060 布局的不同覆盖向量数取 log2）；field13 的 layout_bits=ceil(log2 C(n,3))（karate 13、florentine 9、davis 13、lesmis 17），存档 `side_free_optimal_bits`（按轨道计数）为 12、9、13、15，另列；field13 的 `curve_bits` 只按 T=2、p=1/2 的精确闭式计算（karate 12、florentine 8、davis 13、lesmis 15），不是全查询曲线数；field13 没有 ε=0。
- 结论：跨三套设置，两阶段总位数相对直接发布局都只在部分行更省（theory13 ε=1/100 最省：182/315；field13 最差：8/28），多数行持平或更贵；message_bits 均值都 ≤5.2 位。**相对从零编码曲线（`curve_bits`）**：decision13 两阶段 0 行更省（ε=0：=97/>143；ε=0.01：=105/>135），field13 0 行更省（=7/>21），theory13 ε=0 0 行更省（=153/>162）、ε=0.01 仅 25/315 行更省（=210/>80）。

### 补充 A：独立实现复核（290 行，0 不符）

按 `INDEPENDENT.md` 预注册：`independent.py` 不 import `study/`，独立重写（path/cycle 用带边界/循环窗口词、comb 用真实树半径 r 诱导根邻域同构类；path/comb 用树上消息传递精确 `Fraction`、cycle 枚举 2^n 开边状态；自写 DSATUR 回溯精确色数）。子集为 n≤8 的全部 288 行 + n=14 path r=1 p=4/5 ε∈{0,3/100} 两行，共 290 行。结果：`independent_check.csv` 中 `match=1` 290/290，`summaries/curves/worst_messages/worst_bits` 与 `costs.csv` 逐行一致，**0 不符**；耗时约 2 分 27 秒（n≤8 52.1s，n=14 抽查各约 46–49s）。这使预注册子集从"复跑一致"升级为"独立实现一致"。

### 补充 B：跨设置曲线位数补齐（Q6 更新）

`curves_ext.py` 生成 `curve_ext.csv`：decision13 60 棵树按 `exact.cover` 重算 p=3/4 全期限不同覆盖向量数（bits 分布：30 棵树 12 位、10 棵 11 位、11 棵 10 位、7 棵 9 位、2 棵 7 位）；field13 四图按 T=2、p=1/2 精确闭式枚举全部三种子布局得不同覆盖值数（karate 2981→12 位、florentine 242→8 位、davis 4099→13 位、lesmis 22409→15 位）。`unify.py` 已把这些 `curve_bits` 并入 `unified_costs.csv`，Q6 的 vs 曲线对照见上。注意：decision13 曲线位数复用存档 `exact.cover`、field13 只算 T=2,p=1/2，均不等于"全查询从零编码"的严格下界。

## 失败尝试与边界

- 没有失败的参数组合；Q4 未超时。n=15 的 path/comb 在 ε=0 时出现 `two_stage=16 > L_bits=15`，即两阶段反而比直接发布局多 1 位（如实保留）。
- **独立复核范围有限**：全表 1260 行的 `B_eps` 复算仍复用 `study/theory13/verify.py` 的定义函数和精确色数实现；另有 `independent.py` 对预注册子集 290 行（n≤8 全部 + n=14 path 两行）做不 import `study/` 的独立重算，结果 0 不符（见 `INDEPENDENT.md`），其余行未独立重算。
- 成本口径为**固定长度确定性消息**：`S_bits` 是摘要索引的定长编码，`C_bits` 是不同覆盖向量数的 `ceil(log2)`，`L_bits` 是布局数的 `ceil(log2)`；不含随机化协议、变长编码、调查/计算成本，也不含对特定查询分布求平均的收益。
- 「从头发送」有两种操作化（曲线编码 `C_bits`、布局编码 `L_bits`），二者都报；`study/field13` 的 `side_free_optimal_bits` 基于轨道/不同值计数，与这里不是完全同一个量，论文中不可直接横向等同。
- 网格限制在 n≤17（原网格 n≤14 加餐到 17）、r≤3、p∈{3/10,1/2,4/5}、ε∈{0,1/100,3/100,1/10}，不外推；n=18 因预计超 20 分钟按计划未运行。理论侧（二阶项、度量熵文献对照）本次未做，仅引用 `study/review13/` 的既有核对。
- 扩展的 Q6 统一表只对 decision13/field13 的存档数值做算术汇总，未重跑它们的模拟；field13 的 `layout_bits` 用 `ceil(log2 C(n,3))` 计算，与存档 `side_free_optimal_bits`（按轨道计数）口径不同，两列都给出，不能互相替代。`curve_bits` 由 `curves_ext.py` 补算：decision13 复用 `exact.cover`（p=3/4、全期限），field13 只算 T=2、p=1/2 的精确闭式值，二者均不等同于"全查询从零编码"的严格最小位数。

## 交接

下一步最有价值的是：由另一位复核者用独立实现重算剩余行（当前仅预注册子集 290 行独立重算；全表 1260 行仍复用 `verify.py`）；把 `unified_costs.csv` 的三套设置口径在论文里统一说明（尤其 field13 的 `side_free_optimal_bits` 与 `layout_bits`、T=2 曲线位数的区别）；并决定是否值得为 n=18 单独安排一次超过 20 分钟的运行（预计约 35–40 分钟）。维护者若要收录，需另行更新 `ideas/13/README.md` 的「下一项检验」与首页索引（本实验不改共享文件）。
