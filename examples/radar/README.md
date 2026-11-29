# X 雷达｜用两轮检索建立泵道资料索引

## 第一轮 · 法语与葡语各找一份原件

可以复制这条指令。示例直接给定词表，方便复现。想体验选词时，去掉第二句，让雷达先列主题原词和五个扩展词供选择。

> 使用 $multilingual-evidence-radar 找供市政人员了解泵道规划和运营的机构指南。最终词表为“泵道指南、泵道技术手册”，查加拿大法语区和巴西葡语区。列出机构、原件、页内定位，每部出版物只编一个号。

2026-11-29 实查。法语查询包含 `guide pumptrack Québec aménagement vélos guide PDF`，葡语查询包含 `pump track manual Brasil guia pump track PDF`。两条记录组成可下载重放的[第一轮登记](registry.json)。

| 编号 | 原件与定位 | 能据此判断什么 |
|---|---|---|
| PT-001 | AQLM 与 FQSC 合编，2024 年 6 月。引言的「Objectif et domaine d’application」说明对象和用途。[魁北克专项指南 PDF](https://www.guides-sports-loisirs.ca/pumptrack/wp-content/uploads/sites/22/2024/06/GSL_Pumptrack_FicheComplete.pdf) | 面向市政与公共机构，围绕泵道的规划、组织管理和安全。 |
| PT-002 | Aliança Bike 于 2023 年 3 月发布。葡语版 PDF 第 1–2 页为封面与出版信息，ISBN 978-65-999870-0-7。[机构下载页](https://aliancabike.org.br/cadernopumptrack/) | 发布页说明资料涵盖建设与维护，也供公共管理者理解采购和运营。网页工具遇到附件大小限制，出版信息由本地已有的 62 页原件核对。 |

## 第二轮 · 两条线索增加了几部指南？

> 使用 $multilingual-evidence-radar，从 examples/radar/index.md 续查。候选见同目录 candidates.json。沿用第一轮编号，区分重复入口和独立出版物；给出新增数和判断依据。

在仓库或练习项目的根目录运行以下命令。

```sh
python -X utf8 .agents/skills/multilingual-evidence-radar/scripts/lookup_increment.py --root examples/radar --index index.md --candidates examples/radar/candidates.json
```

| 第二轮线索 | 程序初筛 | 回开原件后的处理 |
|---|---|---|
| PT-001 的 PDF 地址末尾加了 `#page=3` | 已登记，PT-001 | 机构、书名、版次一致。页码只改变打开位置，沿用 PT-001。 |
| Vélo Québec 的自行车公园指南 | 独立对象待核 | 封面署名 Vélo Québec，目录把泵道列为综合公园的一部分。与专项指南同在一个资料平台，书名、编制方和范围不同，登记为 PT-003。[综合指南 PDF](https://www.guides-sports-loisirs.ca/veloparcs/wp-content/uploads/sites/6/2024/12/VQ_Veloparcs_Guide-amenagement-exploitation_2024.pdf) |

结果是 **首轮 2 部，次轮查 2 条线索，新增 1 部，累计 3 部**。程序负责匹配并输出需回开的地址，PT-003 是核对原件之后作出的决定。第一轮登记保留原状，因此重复运行可以看到同样的两项初筛。

下一轮可以从[第二轮索引](index-r2.md)继续。把命令中的 index.md 改为 index-r2.md，重放同批候选，两条都应显示「已登记」。
