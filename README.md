# Collective Decision Lab

**个体判断怎样变成集体决策？** 我们用可复现的计算实验，研究评审制度、组织记忆、信息披露与科研激励。这里汇集 14 个研究方向的初始设计、程序、反例和复验记录。

[六页研究报告](study/paper-evidence.pdf) · [复算指南](docs/reproduction.md) · [Agent 执行手册](AGENTS.md) · [协作约定](CONTRIBUTING.md) · [数据来源](docs/data.md) · [55 条参考文献](study/references.bib)

## 当前研究重点

- **[13 · 网络信息披露](ideas/13/README.md)**　相同的局部统计能否支持不同期限和成本下的干预决策？已在三类网络上得到候选理论结果。优先核查[同一摘要下的布局构造](study/theory13/README.md)和[二阶项](study/review13/second_order.md)。四张公开图只提供拓扑，实际调查成本和社会效益仍待验证。
- **[06 · 评审换届](ideas/06/README.md)**　当选评委选拔下一届时，积累历史评分能削弱他们的相对优势吗？[三个任务的交叉评分](study/jury06/README.md)与[第四任务的自评检验](study/confirm06/README.md)均未支持预期效应。保留负结果、可复用的答卷回放程序及[独立复核](study/audit06/README.md)。

## 第一次运行

Python 3.10 及以上即可离线运行基础实验，无需模型 API、密钥或额外数据。以下命令从仓库根目录执行。

```bash
python lab.py list
python lab.py run 13 06
python lab.py run
python lab.py verify
```

不写编号会运行全部 14 项。每次生成独立的 `runs/` 子目录，包含 `run.json` 和 `screen_run/host_results.json`。基础实验复现最初的设想。要重算后来的论文结果，按[复算指南](docs/reproduction.md)选择 `replay` 任务。历史模型选择题答卷需要[另行恢复](docs/data.md)。

## 14 个方向

每个项目页都保留初始设计，注明已有证据、结论边界、下一项检验和代码位置。编号固定，按问题选择入口。

| 编号 | 研究问题 | 当前最有用的工作 |
|:---:|---|---|
| [01](ideas/01/README.md) | 更弱的评审团能否在复核后胜出？ | 把选队收益与送审收益分开测 |
| [02](ideas/02/README.md) | 单独稳定的版本交接时会放大错误吗？ | 与 05 对照清空、复制和单位换算 |
| [03](ideas/03/README.md) | 助手升级会让机构更容易一起错吗？ | 取得升级前后的配对记录 |
| [04](ideas/04/README.md) | 最先出现的答案会左右讨论吗？ | 分开真实到达时间与文字位置 |
| [05](ideas/05/README.md) | 原成员离开后，组织还记得错误吗？ | 同时测纠错和正确知识流失 |
| [06](ideas/06/README.md) | 谁来挑下一届评审？ | 在独立真值下分离评委能力与评分权 |
| [07](ideas/07/README.md) | 投诉双方都用 AI，错案更容易纠正吗？ | 用已裁定案件区分申请与审理效应 |
| [08](ideas/08/README.md) | 一百条意见到底有几份独立证据？ | 将未知来源关系纳入 11 的决策实验 |
| [09](ideas/09/README.md) | 服务改善后，为什么留存者评分更低？ | 与 07 比较同成本的退出者追访 |
| [10](ideas/10/README.md) | 恢复信任的考核会惩罚主动调查吗？ | 测量解释能否降低后续误用 |
| [11](ideas/11/README.md) | 只准做一次实验，最值得测什么？ | 用简单规则挑战新题，再独立盲测 |
| [12](ideas/12/README.md) | 拟合相同图线的模型能给出相反预测吗？ | 为 13 补充微观规则的敏感性检验 |
| [13](ideas/13/README.md) | 论文要披露多少信息才足够做相同决策？ | 审查理论证明，核算信息成本 |
| [14](ideas/14/README.md) | 证明成本下降后，怎样奖励能帮助下一代？ | 从真实证明中删除依赖，与随机删除对照 |

## 如何参与

**让 agent 参与时，先给它读[执行手册](AGENTS.md)。** [协作约定](CONTRIBUTING.md)提供了可直接交给 agent 的起步提示。

选定编号后，先查 [Issues](https://github.com/lania02/collective-decision-lab/issues) 和 [PR](https://github.com/lania02/collective-decision-lab/pulls?q=is%3Apr)。每份新研究结果写入 `ideas/NN/experiments/<login>/<slug>/`，用[报告模板](templates/REPORT.md)记录前作、基线、复算方法和失败尝试。每个研究 PR 只提交一份结果，维护者另行汇总项目页。

| 资料 | 适合回答的问题 |
|---|---|
| [初筛报告](screening/report.md) · [14 项评审表](screening/review.csv) | 最初看到了什么？哪些反例会改变选题判断？ |
| [新颖性筛查](novelty/README.md) · [47 条中文文献注释](novelty/references.md) · [补充 8 条](study/review13/README.md) | 与已有论文的关键区别在哪里？ |
| [深入研究](study/README.md) · [复核脚本](study/check_report.py) | 哪些命题经受住了后续检验？哪些没有复现？ |

早期材料保留当时的判断。出现差异时，先读项目页和最新检验，核对指标、样本与对照组。原始方案在本地留有哈希记录，未在第三方平台注册。仓库供研究人员协作，包含题目生成逻辑与判分线索。盲测只向受测者提供单条新题。
