# [13] 有限规模披露成本：摘要已知与从头发送

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 13 / MilkGin / finite-disclosure-costs |
| 类型和进度 | 计算补充与复算（描述性，无新证明） |
| 关联任务 | `ideas/13/README.md`「下一项检验」计算部分：补充有限规模精确位数，分别计算摘要已知和从头发送的成本 |
| 基线版本 | `10a4febae71ed4ba36f1929ba018a2268f3c3512` |
| builds_on | `study/theory13/verify.py`（定义函数）、`study/theory13/small.csv`（936 行精确值）、`study/theory13/bounds.py`（构造界）、`study/decision13/`、`study/field13/` |
| 工具与分工 | Python 3.12 标准库；`costs.py` 由 MilkGin 编写与运行 |

## 假设与判据

**参数网格（与 `small.csv` 一致）**：图族 path / cycle / comb；n=5..14；r=1..3 且 `2r+1<n`；p∈{3/10, 1/2, 4/5}；ε∈{0, 1/100, 3/100, 1/10}，共 936 组。

**每个参数组合计算**：

| 量 | 定义 |
|---|---|
| `layouts` | 非空种子布局数 `2^n − 1`（comb 只在脊柱播种） |
| `summaries` | 半径 r、带种子标记的根邻域同构频数摘要的不同取值数 |
| `curves` | 不同覆盖向量 `(F_0,…,F_n)` 的总数 |
| `S_bits` | `ceil(log2 summaries)`，仅发送摘要本身所需位数 |
| `C_bits` | `ceil(log2 curves)`，从零支持所有期限与成本查询所需最少位数（曲线决定全部决策） |
| `L_bits` | `ceil(log2 layouts)`，直接发送种子布局的位数 |
| `B_eps` | 摘要已知时，最坏情况附加位数：对每个摘要类，按两两覆盖向量距离 `>2ε` 建不相容图并求精确色数，取所有摘要的最大值再取 `ceil(log2)` |
| `two_stage` | `S_bits + B_eps`，先发摘要再发附加消息的两阶段总位数 |
| `bound_low/bound_high` | `bounds.budget(n, 2r, p, eps, family)` 给出的构造性下界/上界（仅 ε>0） |

**预注册问题**：

- Q1：给出 936 组参数下上述各量的完整表。
- Q2：两阶段成本相对从头发送是否更省？按图族 × ε 报告 `two_stage < / = / > C_bits` 与相对 `L_bits` 的行数、差值范围。主报告量为行数与差值分布，不做显著性检验。
- Q3：构造界与精确值的差距分布（仅 ε>0）：`bound_low == B_eps`、`bound_high == B_eps` 的行数，界宽中位数与最大值；并单独核对 `path n=14, r=1, p=4/5, ε=3/100` 应为精确 2 位、构造界 0–24 位。
- Q4（限时加餐）：把 n 扩到 15（同一网格其余参数），若单次运行超过 15 分钟则停止、只报 n≤14。

**成功判据**：`costs.csv` 中 936 行的 `B_eps` 与 `small.csv` 的 `worst_bits` 逐行一致；脚本可确定性重跑；REPORT 给出 Q1–Q4 的结果。

**会推翻或中止的情况**：若 `B_eps` 与 `small.csv` 的 `worst_bits` 有任何一行不一致，停止并先报告差异，不继续统计；若 Q4 超时或内存不足，记录并砍掉 Q4；token 接近 150k 时停下询问。

## 方法与复算

从仓库根目录运行：

```bash
python ideas/13/experiments/MilkGin/finite-disclosure-costs/costs.py \
  --out ideas/13/experiments/MilkGin/finite-disclosure-costs/costs.csv
python lab.py replay theory13 --out runs/13-baseline   # 约 75 秒，核对基线 small.csv
```

`costs.py` 只 import `study/theory13/verify.py` 与 `bounds.py` 的定义函数（不修改共享文件），用精确有理数/整数重算每个参数组合的摘要数、覆盖向量数、精确色数与构造界，再计算上述派生量；结果写入 `costs.csv`。`runs/` 与 `.jsonl` 不入库。基线复算实测约 75 秒（本机 Python 3.12）。

## 边界

不做新证明、不改 `study/` 与 `ideas/13/README.md`；理论侧（二阶项、度量熵文献对照）只引用 `study/review13/` 的既有核对，不声称完成证明复核。n≤14 的精确色数由精确整数运算得到；不同环境的浮点不参与判等。网格之外的规模（n>15、其他 p 或 ε）不外推。只计算 `small.csv` 同一模型下的固定长度确定性消息成本，不含调查或计算成本，也不含随机化协议。
