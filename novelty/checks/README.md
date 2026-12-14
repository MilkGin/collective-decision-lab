# 计算复核

> 历史答卷比较需要[可选输入](../../docs/data.md)。数学核查和现有汇总表可以直接使用。

在解压副本的 checks 目录运行。随包保存了计算输出，运行同名脚本会重写对应表格。此次环境为 Python 3.12.14、NumPy 2.3.5、pandas 2.2.3、SciPy 1.17.0 和 g++ 14.2.0。除重取原始答卷外都可离线复核。

## 13　数学模型

```bash
python cycle.py
python disclosure.py
python tolerance.py
```

三个脚本只需 Python 标准库。cycle.py 穷举小环并把端点公式与逐点概率比较，对十节点示例另穷举开边状态。disclosure.py 用有理数检验所有分拆都可以实现，并从覆盖率曲线反推间隔。tolerance.py 用穷举着色求每种摘要所需的消息数，仅适合小环。

## 13　意见模型

输入表 data/features.csv 与 data/nested27.csv 来自上一轮 842 个小环代表的枚举与独立仿真，每个布局 8,192 对发现样本。下列命令从发现表挑选候选，并用随附的新批次均值复核。

```bash
python select13.py
python oriented.py
python validate13.py
python verify_oriented.py
python sanity.py
```

要重新生成复测样本，在两个挑选脚本结束后、统计脚本运行前执行以下命令。两个模拟的起始种子不同，种子按布局与批次确定。请保留布局输入顺序。

```bash
g++ -O3 -std=c++17 -fno-math-errno -fopenmp simulate.cpp -o sim
OMP_NUM_THREADS=4 ./sim 128 1024 0 90341336 < layouts.csv > confirm13.csv
OMP_NUM_THREADS=4 ./sim 256 1024 0 177293436 < oriented.csv > rerun13.csv
```

classes.csv 是发现样本上的初筛，跨阈值类数受模拟噪声影响。pairs.csv 中 range 取发现阶段跨度最大的一对，成本定为发现时的中点。around009 使用已经选好的示例成本 0.009，最大化两端到成本的较小距离。先按忽略反向的窗口等摘要选出 16 个布局，再按保留方向的五位窗口选择两对，见 oriented.csv。每个布局的标准误来自独立批次均值。两批统计脚本都采用 20 项校正，近似临界值使用各自批次数减一的自由度。区间只体现给定模拟规则下的蒙特卡洛误差。sanity.py 核对有向窗口匹配对的边数和邻居计数，以及成本积分等式。

## 06　历史答卷及合成模型

```bash
python compare06.py
python stable06.py
python interaction.py
python audit06.py
python shuffle06.py
python succession.py
```

- compare06.py 生成各轮结果 out06.csv、后五轮学科均值 subject06.csv 与起点比较 paths06.csv。随机重抽的参考者在第一轮和现任组相同，此后每轮抽五人。draw 直接随机入席，random_voter 按随机参考组给出的分数选人，pool_voter 按全部十人给出的分数选人。
- stable06.py 在同一题流加入全员投票、累计换届、前五轮后固定组。rolling_self 使用每轮实际在任的组分别定标，再对十名候选逐人累计评分。不同届定标的历史分数不会被追溯重算。interaction.py 在学科内配对相减，单位为百分点。重抽使用学科作为单位。
- audit06.py 复核只影响当轮答案。先按票差从低到高复核，同分按均匀抽取的期望计，数量取整。shuffle06.py 的扰动只用于选人，评估仍用真实作答。succession.py 独立运行，按有理数枚举三席二元模型，遇到完全同分按强者优先，正文结论使用严格不等式。
- data/letters.csv 只保留题目标识哈希、类别、题源、真值和选项。十个模型的编号为 16、18、37、38、40、43、44、47、48、51，名称及原始压缩包校验值见 data/sources.csv。以题干、选项顺序、真值、类别和来源对齐，排除单模型内重复键，17 份五样例记录共有 11,636 题，再取十个模型均有合法选项的 11,288 题。有需要可进入 data 目录，以 python extract.py cached_inputs 联网重建选项表。原始数据的使用条件以[项目主页](https://github.com/TIGER-AI-Lab/MMLU-Pro)及相应来源为准。
- 日志和 CSV 均保留以便直接核查。旧版 panels.py 未参与本轮比较，压缩包不附该脚本。固定种子重抽用于描述该数据集上的波动，不作多重发现后的确认性推断。
