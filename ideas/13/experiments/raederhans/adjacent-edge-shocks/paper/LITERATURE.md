# 第一篇论文的文献查新和引用边界

核查日期为 2026 年 12 月 22 日。对应 [Classification.tex](Classification.tex) 和 [15 页英文稿](Classification.pdf)。[逐批检索词和公开接口](search.tsv) 可复查，检索顺序会随索引更新改变。

## 结论

在本轮能够检索、比对的资料中，**没有找到一份可核实的文献同时给出同一冲击模型下的全部最优图和全部不存在区间**。尤其未找到缺两边问题在九点出现严格内点逆转、任意规模的六档分类、以及统一清单上的逐系数最优图名单。这个结论受检索日期、覆盖和全文可获得性限制。摘要或投稿信不宜使用“首次解决近正则猜想”“首次提出端点法”等表述。

最接近的两条线索性质不同。[Romero 的 v1](https://arxiv.org/html/2612.20479v1) 可以直接读到模型与定理。一条比本项目最早分类提交更早的登记摘要报告了实质性重叠，原记录当天被移除。正文第 2 节脚注披露其题名、登记署名、状态和局限，不把它收入证明依据。

## 重点复查 · 移除记录为何还能搜到

| 核对对象 | 2026-12-22 看到的结果 |
|---|---|
| [Zenodo 版本页](https://zenodo.org/records/25363072) 和 [总记录页](https://zenodo.org/records/25363071) | 两条入口均返回 HTTP 410，最终显示版本号 25363072 的移除页。页面原文为 “Reason for removal: Spam”、 “Removed by: Admin”、 “Removal note: User was blocked”、 “Date of removal: December 18, 2026”。没有可下载正文。 |
| [DOI 总记录](https://doi.org/api/handles/10.5281/zenodo.25363071) 和 [版本号](https://doi.org/api/handles/10.5281/zenodo.25363072) | 两个 Handle 查询均为 responseCode 1，分别指向 zenodo.org/doi/ 下的相应编号。解析登记可以和移除页同时存在。[Zenodo 存档政策](https://about.zenodo.org/policies/)解释了这一做法。 |
| [DataCite 总记录](https://api.datacite.org/dois/10.5281/zenodo.25363071) | 本次读到状态 findable，登记日期 12 月 18 日，题名 *Why uniform reliability under adjacent edge failures forces almost regularity*，署名字段为 Zixuan He。HasVersion 指向末位为 72 的编号。单独请求版本元数据返回 404。署名和单位均未经核实。 |
| [OpenAlex W7252707401](https://api.openalex.org/works/W7252707401) | 合并了两个 DOI 的位置，未给出可读 PDF。以题名、两编号、登记署名配合模型词搜索，未找到另一个可核读版本。 |

**如何解释。** 域名与 DOI 登记都真实存在。平台已标记这项内容为 Spam，登记摘要不能作为通过评议的论文或有效证明使用。移除页也没有给出数学鉴定，不据此推断结论真伪、实际作者或移除背后的具体行为。保留这个线索是为了准确说明曾经公开报告过哪些主张。

该摘要的模型与本文相同。它报告了近正则性、均度低于三时的单项致命数 $3n-2m$、高均度的割和孤立计数、树存活指数，以及把 Prüfer 次数平分给内部点、其余边加在叶子间的构造。在奇数 $D$ 满足 $D\le 2m/n<D+1$ 时，摘要报告了 $D=3,n\ge9$ 或 $D\ge5,n\ge2D$ 的不存在性，并提到六至八点的双冲击比较。这些与本文第 4、6–8 节直接重叠。摘要没有列出完整的全参数分类、环秩三的唯一最优结构、九点内点估计或定理 2。缺失的全文有无更多内容无法判断。

本地最早的分类提交为 `f0891d7`（2026-12-21）。上述摘要的登记日更早。本次查新之前的项目记录只列出了 Romero 等文献，时间戳不能单独证明原创性或独立性。若出现可核验的新版本，应逐条重新比较。

## 同题与邻题

| 来源及实际核读范围 | 和本稿的关系 |
|---|---|
| [P. Romero, *Uniform reliability under dependent failures*, arXiv:2612.20479v1](https://arxiv.org/html/2612.20479v1)，核读全文 | 12 月 13 日 v1。第 2、4 节的单位时间指数钟等价于每个相邻边对独立地以 $1-p$ 激活。引理 5 证明中有冲击多项式，定理 8 和 11 列出路径、环和全部简单 theta 图，第 5 节提出近正则猜想。本文定理 1 第一行和第 3 节展开式均标明归属。 |
| [Prove2Me 的路径条目](https://prove2.me/theorems/7d6101a5-c5d8-525e-8de0-2ecf4bdca7e7)与[环条目](https://prove2.me/theorems/acbe6512-385e-5004-b88c-f66f5e6cb718)，核对命题页 | 对应 Romero 定理 8 的两个分项。没有在本次工作中编译这些 Lean 项目，也不声称本文已经形式化。 |
| [Marshall–Olkin 1967](https://doi.org/10.1080/01621459.1967.10482885)、[Matus 等 2019](https://doi.org/10.1109/TR.2018.2865707)、[Botev 等 2016](https://doi.org/10.1145/2775106)，核对出版元数据及模型说明 | 多元指数分布与依赖失效的网络建模、估计背景。一般的共同冲击机制早已存在。 |
| [Barrera、Cancela、Moreno 2015](https://doi.org/10.1016/j.orl.2014.12.014)，核读摘要 | 依赖失效下的拓扑优化。为风险关联改变设计提供背景，与在固定边数下枚举所有全区间最优图的目标不同。 |
| [Harary 1962](https://doi.org/10.1073/pnas.48.7.1142)，核对书目 | 用环幂和最远边构造高连通图有经典来源。本文单独证明所需的非平凡割严格性和偶数度孤立计数。 |
| [Romero 2022 综述](https://doi.org/10.1002/net.22085) 与 [Kelmans 1981](https://doi.org/10.1007/BF01904874)，核读综述相关段落和原论文元数据 | 独立边模型已有完全图减匹配的最优性。本文缺两条边的排序变化体现了依赖机制的影响。 |
| [Landgren 与 Steif v2](https://arxiv.org/html/2407.20217v2)，核读定理 8.3、9.7 | 独立边下环秩三使用均衡的 $K_4$ 细分，环秩四对应 $K_{3,3}$ 的均衡弱细分。本文环秩三集中细分一条边，环秩四从七点起无全区间最优图。 |
| [Romero 与 Safe 2026](https://doi.org/10.1016/j.dam.2025.10.028)，核读期刊摘要及[预印本记录](https://arxiv.org/abs/2303.00813) | 独立边下首次可能发生不存在性的环秩为五。摘要中的边失效概率与本文单项冲击静默概率含义不同。 |
| [Graves 2023](https://doi.org/10.1002/net.22141)、[Romero 的 strong graphs 预印本](https://arxiv.org/html/2412.20702v1)，核读摘要和定义 | 前者给出两图可靠度逐点序不推出连通生成子图逐系数序的例子。后者还涉及分量数上界。本文定理 2 对统一冲击清单上的全类最大元成立，不泛化到任意两图。 |
| [Marichal、Mathonet、Waldhauser 2011](https://doi.org/10.1016/j.jmva.2011.05.007) 与[冲击模型的系统签名](https://arxiv.org/abs/1507.04143)，核读摘要及可交换性表述 | 给定激活数后均匀抽取和混合表示是已有的概率思想。本文需要另证的是每个正例都逐系数压过所有竞争图。清单中有无效项，故直接作计数证明。 |
| [固定冗余的局部最优图](https://arxiv.org/abs/2603.01256)、[最大生成树数与近正则性](https://arxiv.org/abs/2612.25831) 和 [split reliability 记录](https://zenodo.org/records/23450264)，核读公开摘要 | 独立边端点最优、最大化树的总数、两终端分离分别是其他目标。本文近零比较的是树所需静默项数和不同事件的数量。 |

## 检索方法与局限

以 Romero 题名和 arXiv 编号为种子，向后查其引文与独立边模型，向前查引用和 2026 年 12 月的新记录。关键词覆盖相邻边、共同冲击、依赖失效、near/almost regular、固定环秩、删匹配、system signatures 与 strong graphs，另有西语查询。第二轮用登记题名、标识符及作者字段复核。结果按模型、图类、优化量、参数范围和结论强度比对。

下表仅统计 [search.tsv](search.tsv) 中的发现性查询。后续单条核对、重复抓取、失败请求及只检查平台状态的请求不计入。Parallel 按每批返回前 10 项，论文库每批前 30 项。其他接口的筛选条件和截断值见对应 URL。

| 来源 | 批次 | 返回条目含重复 | 库内去重 | 关键词初筛命中 |
|---|---:|---:|---:|---:|
| Parallel 网页 | 22 | 220 | 110 | 35 |
| Firecrawl 论文库 | 6 | 180 | 137 | 16 |
| OpenAlex | 21 | 186 | 173 | 4 |
| Crossref | 6 | 160 | 154 | 15 |
| DataCite | 17 | 65 | 58 | 5 |

网页用小写 URL，论文索引用主标识，其他来源优先用小写 DOI，缺失时用记录号或题名。初筛在标题及可用摘要、摘录中查找种子编号或移除记录编号，或在 55 个字符内同时出现两组英文词干。第一组为 uniform、strong、reliab、all-terminal，第二组为 dependen[t/c]、incident edge、adjacent edge/pair、2-reliable、pair shock。两组顺序不限，忽略大小写。再人工比对候选与经典邻题。统计仅供复查，不能把各库条目数相加当作独立论文数或全文阅读数。

OpenAlex 对 [Romero](https://api.openalex.org/works?filter=cites:W7252445362) 和[移除记录](https://api.openalex.org/works?filter=cites:W7252707401) 的引用查询当时均返回 0，近几日的索引延迟尤其明显。Semantic Scholar API 未获得稳定结果，未穷尽 MathSciNet、zbMATH、Scopus、Web of Science、非公开稿件等渠道。未核读的全文不作否定性推断。投稿日前应按同一清单刷新近一月记录，并再次核对 Romero 的版本和被移除题名。
