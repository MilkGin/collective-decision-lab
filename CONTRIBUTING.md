# 一起做研究

[方向索引](README.md) · [合作方 Agent 执行手册](AGENTS.md) · [研究报告模板](templates/REPORT.md) · [复算指南](docs/reproduction.md)

## 给合作方的起步提示

将下面这段交给你的 agent，替换方向、任务和授权范围即可。若只需要复核已有 PR，请给出 PR 号及要查的关键主张。

> 先读仓库根目录 AGENTS.md。我负责 13 号，请独立核对小规模路径图的最少位数。查已有 Issue、PR 和结果，列出与前作不同的检验。保留原始方案和参考表，给我可复算的证据、失败尝试、自检结果及 PR 草稿。本次只在本地工作。

## 从认领到合并

| 阶段 | 谁负责 | 完成条件 |
|---|---|---|
| 认领 | 研究负责人 | 查重后在已有 Issue 续接，或按[研究计划](.github/ISSUE_TEMPLATE/research.md)记录子问题、范围、依赖和分工。有复现问题可用[差异模板](.github/ISSUE_TEMPLATE/reproduction.md) |
| 执行 | 作者及受托 agent | 先复现相应基线。确认性研究先提交计划，随后提交结果。负结果和反例同样保留 |
| 提交 | 每组一位整合者 | 一个研究 PR 只新增一个实验目录，按[PR 模板](.github/pull_request_template.md)写清前作、变化和证据。同一任务的修订推回原分支 |
| 复核 | 另一位同事或独立 agent | 记录核查的提交 SHA，在隔离环境复跑最小例子或检查关键证明，区分数值吻合、假设成立与可推广性 |
| 收录 | 维护者 | 按最新主线与 PR 内容决定合并。单独汇总到项目页和书目，保留旧判断的依据与失败条件 |

研究分支采用 `NN/<login>/<slug>`，新增目录为 `ideas/NN/experiments/<login>/<slug>/`。例如，分支 `13/octocat/path-gap` 对应 `ideas/13/experiments/octocat/path-gap/REPORT.md`。题号沿用 01–14。后续改进另建目录，报告的 `builds_on` 指向前一份证据。共享脚本、协作规则、索引或存档纠错走单独的维护 PR。

## 提交前

从根目录运行。研究结果 PR 在暂存本次文件后，额外运行 `python -m tools.check_submission --base origin/main`。若主仓库远端名为 `upstream`，改用 `upstream/main`。

```bash
git status --short --branch
git diff --cached --check
git diff --cached --name-status origin/main
python lab.py verify
python -m unittest discover -s tests -v
```

目录检查只核对新增范围、报告存在性及部分敏感文件名。作者和复核者仍需检查内容、逐项复算、确认输入权利和独立样本单位。CI 自动运行离线测试，不会下载答卷、替你运行所有深入实验或决定是否合并。

## 维护时注意

- 保护事前协议、哈希、原始 `design.md` 及冻结数据。项目页保留与设计页相同的首行和 `python lab.py run NN` 入口。修订已有结论时给出版本、证据与影响范围。
- 新增文献附 DOI、作者稿或原始项目链接，说明对假设或新颖性的影响。合并书目用唯一 BibTeX key。
- 入口与批量计算分离。新增输入依赖时检查 `tools/replay.py` 的复制范围。部分历史变体从源码文本生成，修改 `screening/screen.py` 或 `screening/simulate.cpp` 后核对生成结果。不要批量转换 CSV 换行。
- 按[数据说明](docs/data.md)处理答卷、日志和盲测。若复核者无法取得必要输入，请标出实际核查的范围。

协作方式参考 Few Shots 的 [PR #62](https://github.com/few-shots/few-shots/pull/62) 与 [PR #64](https://github.com/few-shots/few-shots/pull/64)。两次提交分别保留证据，后者标明前作。本仓库采用可追溯的研究记录与人工合并，允许贡献未达预期的结果。
