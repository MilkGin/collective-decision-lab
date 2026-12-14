# 数据、盲测与复用范围

[首页](../README.md) · [复算指南](reproduction.md) · [答卷输入校验值](inputs.sha256)

## 哪些材料在仓库里

- 初始设计取自 `cloud_screen_20261213.zip` 中 14 张实验卡，保留问题、参数、判据和检索线索。省去重复的会话操作指令与代码段。[原包和脚本指纹](source.sha256)用于回溯来源。基础程序与原包逐字节一致。
- 第一阶段保存独立生成的模拟、汇总表和程序对照。12、13 的既有模拟摘录见[原始范围说明](../screening/extras/SOURCES.md)。四张公开网络保存拓扑、结果和[NetworkX 许可](../study/field13/NETWORKX_LICENSE.txt)。逐布局压缩表由 `field13` 任务重建。
- 为保持各阶段可复算，部分训练表在后续目录保留冻结副本。更新早期结果时不要自动覆盖后续实验输入。
- 逐题历史模型答卷、相关题号表、题库生成后的答案文件、原始模型输出、下载缓存和编译程序不入库。普通阅读、全部 14 项基础实验、存档表校验和 13 号各项实验均无需答卷包。

## 有离线输入包时

在仓库根目录运行。示例假定 ZIP 在仓库外的上一级目录。

```bash
python lab.py restore ../collective-decision-inputs.zip
python lab.py verify
python lab.py replay jury06
```

恢复程序先验证全部 9 个文件的名称和 SHA-256。MMLU-Pro 的同一份选项表会写到两个历史脚本各自读取的位置，因此共 10 个本地路径。已有文件内容不符时停止。上述路径已列入 Git 忽略规则。完整输入可用时，验证程序还会检查 12,432 道题与 20 个模型的选项结构。

## 从固定上游版本重建

无离线包时可按实验选择重建。以下 Bash 命令从根目录开始，需 curl、可访问原始仓库的网络及足够磁盘空间。三个外部任务的上游文件合计约 1.34 GB，另有 MMLU-Pro 和 MC1 原始文件。使用新的 `runs/rebuild` 目录，命令不向模型发送请求。上游权限、可用性或许可条件可能变化。下载或校验失败时先核查[来源版本](../study/extra06/sources.csv)，不要用其他版本静默替换。

```bash
set -e
python -m pip install duckdb==2.0.1
mkdir -p runs/rebuild/screening
cp screening/sources.csv screening/extract.py runs/rebuild/screening/
(cd runs/rebuild/screening && python extract.py cached_inputs)
python study/extra06/derive.py --fetch --cache runs/rebuild/raw/three --out runs/rebuild/study/extra06
python study/confirm06/data/extract.py --fetch --cache runs/rebuild/raw/mc1 --out runs/rebuild/study/confirm06/data
(cd runs/rebuild && sha256sum -c ../../docs/inputs.sha256)
python -m tools.pack_inputs runs/rebuild
python lab.py restore runs/rebuild/inputs.zip
python lab.py verify
```

| 输入 | 原始版本与质量检查 |
|---|---|
| `screening/letters.csv` | [MMLU-Pro 文件清单](../screening/sources.csv) · [筛选方法](../screening/README.md) |
| `study/extra06/` 下 5 张答卷和 items.csv | [ARC、HellaSwag、WinoGrande](../study/extra06/README.md) · [模型版本](../study/extra06/sources.csv) |
| `study/confirm06/data/` 下 MC1.csv 和 items.csv | [TruthfulQA MC1](../study/confirm06/data/README.md) · [模型版本](../study/confirm06/data/sources.csv) |

## 实验隔离与许可

04、08、11 的题目生成器、程序基线和合成对照表含判分线索。正式盲测应换新种子，冻结题目与基线，受测者只看单条 prompt。请勿分享整个仓库、批量答案、未脱敏日志或解析密钥给受测者。

各数据集、论文和第三方代码适用各自的使用条件。尤其注意 [ARC 的署名与相同方式共享条款、HellaSwag 上游素材通知及模型日志的许可边界](../study/extra06/README.md)。本仓库暂未为团队原创部分指定对外开源许可证。对外发布前，分别核查原创代码、数据和文献附件的授权范围。
