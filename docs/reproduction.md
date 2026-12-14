# 复算指南

[首页](../README.md) · [数据准备](data.md) · [当前研究证据](../study/README.md)

## 基础检查

建议使用 Python 3.12。下列命令仅用标准库，从仓库根目录执行。

```bash
python lab.py list
python lab.py run 01 03 06 --seed 20261213
python lab.py run
python lab.py verify
python -m unittest discover -s tests -v
```

`run` 原样调用[基础程序](../screening/screen.py)。无编号时运行全部。随机种子只影响使用随机数的环节。默认输出到 `runs/<UTC时间>-<任务>/`，也可指定尚不存在的新目录，例如 `python lab.py run 13 --out runs/demo13`。同名目录存在时停止，不覆盖已有文件。

| 输出 | 用途 |
|---|---|
| `run.json` | 任务、UTC 启动时间、Python 版本、状态。基础实验另记编号与种子 |
| `screen_run/host_results.json` | 各方向基础结果、证据类型及模型调用次数。包含答案信息 |
| `screen_run/review.csv` | 待填写的本次评审表。已有判断见[完整初筛表](../screening/review.csv) |
| `screen_run/public_04.jsonl`、`public_08.jsonl` | 仅选相应方向时生成，盲测每次只取一条 prompt |
| `screen_run/worlds_14.csv` | 14 号基础模拟，40 个世界各 6 个条件 |

`verify` 检查索引、相对链接、方案哈希、已安装的答卷输入及保存的结果表。它不跑所有模拟。单元测试会重新执行 14 项基础实验，并检查重复运行、目录保护及异常数据包。不要用 `python -O` 跳过研究程序的断言。

## 深入复算

下列命令适用于 Linux 或 WSL。完整环境使用 Python 3.12，编译步骤使用支持 C++17 和 OpenMP 的 g++，以及 Bash、GNU coreutils。理论复算单独使用标准库即可。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python lab.py replay challenges
python lab.py replay theory13
```

`replay` 把代码和必要输入复制到新目录，在其中重算。各任务沿用原方案的种子。标准输出保存在 `run.log`，结果文件位于该次运行目录中与原项目相同的相对路径。例子如下。

```bash
python lab.py replay theory13 --out runs/proof-check
diff -u study/theory13/small.csv runs/proof-check/study/theory13/small.csv
```

| 任务，接在 `python lab.py replay` 后 | 操作 | 核对的代表结果 | 额外要求 |
|---|---|---|---|
| `challenges` | 复算基础项、反例、11 号题库和 14 号扩展 | [30 个退出情景](../screening/09.csv)、[9,600 个世界条件](../screening/14.csv) | NumPy、pandas |
| `panels` | 01、03、06 的历史答卷对照 | [逐学科选队](../screening/panels.csv) | MMLU-Pro 输入 |
| `screening` | 重跑第一阶段，沿用网络仿真存档批次，另做 432 次判分核验 | [筛选表](../screening/review.csv)、[跨图预测](../screening/transfer_graphs.csv) | MMLU-Pro 输入 |
| `memory06` | 发现阶段的换届、历史评分和机制对照 | [交互](../novelty/checks/interaction.csv) | MMLU-Pro 输入 |
| `jury06` | 三个新任务的主检验、敏感性检验和四人评分对照 | [主区间](../study/jury06/inference.csv) | 三任务输入 |
| `holdout06` | 第四任务及与前三任务条件对齐的比较 | [第四任务区间](../study/confirm06/inference.csv) | 三任务和 MC1 输入 |
| `audit06` | 逐题独立复算并与固定参考结果比较 | [37 种规则审计](../study/audit06/audit.csv) | 三任务输入、g++ |
| `cycle13` | 较早的环模型、整数分拆和容差核查 | [小环验证](../novelty/checks/cycle_test.csv) | 标准库 |
| `theory13` | 三族图、构造界、逐边枚举、二阶项检查 | [936 组参数](../study/theory13/small.csv) | 标准库 |
| `trees13` | 两类树上精确计算、统一条件比较和着色 | [最少位数](../study/decision13/exact_bits.csv) | NumPy、pandas |
| `field13` | 公开图的两步穷举、四步模拟复测与证书 | [28 组证书](../study/field13/certificates.csv) | NetworkX、igraph、g++ |
| `ore13` | 从固定模拟批次重算意见模型结果 | [排序和行动收益](../study/ore13/effects.csv) | NumPy、pandas、SciPy |
| `ore13-full` | 重建 48 张图与全部 786,432 对轨迹，再统计 | [逐图增益](../study/ore13/by_graph.csv) | 另需 g++、OpenMP |

## 进一步核查

- 第一阶段的完整轨迹重建耗时最长，先恢复 MMLU-Pro 输入，再执行 `mkdir -p runs` 和 `bash screening/reproduce.sh runs/initial-full`。第二阶段的小环筛选与模拟复测见[专门说明](../novelty/checks/README.md)。
- 数字比较先确认分母、筛除条件及种子。相同环境下可用 `diff`，不同编译器与数学库可能出现浮点末位差异。重现论文判断时对照区间和结论是否跨越预定门槛。
- 最初的设计、文献筛查和后续协议属于不同阶段。初筛评审表由研究笔记生成，复跑脚本不会自动形成新的主观评审。09 的情景数按程序和结果表更正为 6×5。
- 各阶段的底层脚本大多假设在脚本所在目录运行，可能改写同名表。若需要手工调试，使用独立副本。重排六页报告另需 Pandoc、Matplotlib、Playwright、Chromium 和 Noto CJK 字体，见[报告说明](../study/README.md)。
