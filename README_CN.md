# Cappy Retail Benchmark

[English](README.md) · [运行指南](RUN_CN.md) · [实验方法](METHODOLOGY_CN.md) · [Cappy 答卷](evidence/README_CN.md) · [实验归档](published-runs/)

Cappy Retail Benchmark 基于 [Cube Semantic Layer Benchmark](https://github.com/cubedevinc/semantic-layer-benchmark)，将评测范围从单次生成 SQL 扩展到数据分析 Agent 交付的最终答案。测试使用微软 Contoso 零售示例数据，比较 Cappy Agent 在不同上下文下回答同一组业务问题的准确率。

## 研究问题

1. 使用自然语言业务上下文时，Cappy Agent 回答零售业务问题的准确率如何？
2. 没有单独编写业务语义文档时，Cappy Agent 能否从已有的问题和 SQL 示例中学习业务约定，并用于回答新问题？

## 数据与题库

测试使用 Apache Doris，原始数据来自 [Kaggle Contoso v8](https://www.kaggle.com/datasets/bhanuthakurr/cleaned-contoso-dataset/versions/8)。[导入脚本](scripts/setup_doris.py)从 [ContosoRetailDW](https://huggingface.co/datasets/jocapc/ContosoRetailDW/blob/426e359ebcb0b6b90583fec93706bd718bbb6687/DimProduct.zip) 补回缺失的 284 个商品，并检查两张销售事实表中的每条记录能否关联到商品维表。修复后的数据库包含 25 张表、34,326,475 行和 2,517 个商品。

| 题集 | 题号 | 题目来源和用途 |
|---|---|---|
| [Main100](fixtures/doris_main100.json) | q1–q100 | 沿用 Cube 的 100 道题，分五档难度，每档 20 题。[修正原题和参考 SQL 中的错误](QUESTION_CHANGES.md)后，比较有无业务语义时的表现。 |
| [ICL20](fixtures/doris_icl20.json) | q101–q120 | 另行设计的 20 道题，用于测试上下文学习（ICL），考察如何把业务约定和已有指标用于新的分析任务。 |

## 实验设计

各组使用独立的 [Cappy Agent](https://getcappy.ai/) 项目，数据库、作答模型和工具保持一致。Cappy 26.6.1 内置通用分析规则和 Doris 方言指引。每组的 [`agent.md`](contexts/README_CN.md) 都包含相同的 5 条评测指令，约定何时澄清、如何交付和核对答案。下表列出各组可用的上下文和作答题数。

| 项目上下文 | Agent 可读取的资料 | Main100 | ICL20 |
|---|---|---:|---:|
| 仅表结构 | [25 份表文档](contexts/tables/)，包含字段、类型、粒度、键和关联 | 100 | 20 |
| 表结构 + 业务语义 | 表文档、[业务规则](contexts/cappy/playbooks/)和[指标定义](contexts/cappy/metrics/) | 100 | 20 |
| 表结构 + SQL 示例 | 表文档和 [Main100 的 100 组题面与参考 SQL](contexts/cappy_question_sql_pairs/agent.md) | - | 20 |

示例中包含 Main100 的参考 SQL，因此示例组只回答 ICL20。Main100 的 100 道题各在两组中作答一次，ICL20 的 20 道题各在三组中作答一次。完整测试共生成 **100 × 2 + 20 × 3 = 260 份答卷**。

### 执行与评分

1. **Agent 作答。** 每题开启独立会话，关闭跨会话记忆。Cappy Agent 可以读取本组文档，通过只读连接多次查询，并以文字、表格、图表或文件交付答案。作答时看不到当前题的参考 SQL 和参考结果。
2. **生成参考结果。** 评测程序在 Doris 上独立执行参考 SQL，将结果保存在 Cappy 项目之外，供评分使用。
3. **评审答案。** [评分程序](benchmarks/text_to_sql/scorer.py)对可比较的结果做全量核对，再将题面、参考 SQL、查询结果证据和用户能看到的答案交给评审模型。

每组分别统计两项通过率，分母为该组题数。

| 指标 | 通过条件 |
|---|---|
| Strict | 结果逐行匹配。只要字段含义和数值一致，列名不同、列顺序不同或多出辅助列都可以接受。 |
| Analytical | 包含所有 Strict 通过的答案，也接受业务上等价的表示。例如，增长率写成 0.125 或 12.5% 都可以。 |

## 离线复算

[本轮 260 份答卷](evidence/README_CN.md)使用 Cappy 26.6.1 发布前构建和 Apache Doris 4.1.5。运行 `python3 scripts/reference_results.py` 即可从本地记录复算五组成绩，无需密钥或数据库。详见[本轮报告](REPORT_CN.md)。

## 运行完整测试

一键运行使用 **Cappy 26.6.1** 和 **Apache Doris 4.1.5**。详见[运行环境](METHODOLOGY_CN.md#运行环境)。

### 环境要求

- Bash 和 Docker Compose v2 或更高版本，支持 ARM64 或 x86-64 Linux 容器。
- 建议为 Docker 分配至少 10 GiB 内存，预留 15 GB 磁盘。首次运行需要联网下载镜像、Cappy、依赖和数据。
- DeepSeek API 密钥。使用默认评审模型时还需要 Kimi API 密钥。

### 配置和运行

在仓库根目录创建本地 `.env` 文件，或设置同名环境变量。两种配置都由 DeepSeek Flash 作答，选择其中一种运行即可。**每次执行都会重新生成答卷并评分，产生模型费用。**

| 评审模型 | 需要的环境变量 | 完整运行命令 |
|---|---|---|
| Kimi K3.2 Flash（参考实验配置） | `DEEPSEEK_API_KEY`、`KIMI_API_KEY` | `bash run.sh --full` |
| DeepSeek Flash | 仅 `DEEPSEEK_API_KEY` | `bash run.sh --full --judge-model deepseek-flash` |

第二种配置由同一模型作答和评审。比较结果时应注明评审模型，分开报告两种配置的成绩。

[启动脚本](run.sh)创建 Doris 和 Cappy 两个容器。[评测程序](scripts/compose_benchmark.py)完成数据导入、项目初始化、作答、评分和汇总。五组依次运行，每组四路并发。退出时清理临时容器，保留下载缓存和运行结果。手动部署、数据缓存和故障处理见[运行指南](RUN_CN.md)。

### 输出目录

每次运行在 `runs/compose/<批次>/` 下生成一份英文报告和逐题记录。

| 文件 | 内容 |
|---|---|
| `report.md` | 作答和评审模型、各组通过率、耗时及未通过的题目 |
| `scores.csv` | 题号、题面、实验组、两项判定、评审理由和评审模型 |
| `<题集>-<项目配置>/` | 运行参数、参考结果、实际答卷和逐题评分 |

## 参考结果

2026 年 12 月 31 日，DeepSeek Flash 作答，Kimi K3.2 Flash 评审。表中数值为通过题数与计分题数。

| 题集 | 项目上下文 | Strict | Analytical |
|---|---|---:|---:|
| Main100 | 仅表结构 | 54/100 | 70/100 |
| Main100 | 表结构 + 业务语义 | 67/100 | 92/100 |
| ICL20 | 仅表结构 | 14/20 | 14/20 |
| ICL20 | 表结构 + 业务语义 | 17/20 | 20/20 |
| ICL20 | 表结构 + SQL 示例 | 20/20 | 20/20 |

Main100 和 ICL20 使用同一零售数据库。ICL20 的示例组使用经过核验的 Main100 题面和参考 SQL。详见[实验方法与局限](METHODOLOGY_CN.md)及[逐题答卷](evidence/README_CN.md)。

## 许可

代码沿用上游声明的 [MIT 许可](LICENSE)。数据集分别遵守各来源的使用条款。
