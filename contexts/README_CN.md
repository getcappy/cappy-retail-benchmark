# Cappy 项目文档目录

[English](README.md)

每个项目只加载一个入口和共享表文档。运行 [init](../RUN.md#run-live) 时，[项目构建代码](../benchmarks/text_to_sql/projects.py)把所选目录下的文件放到项目根目录，再挂入共享的 `tables/`。本页供读者查阅，不会发给模型。

三个入口文件的 [`Answering questions`](cappy_schema_only/agent.md#answering-questions) 部分完全相同，包含 5 条评测指令。其余内容按组变化。通用分析规则和按连接类型加载的 SQL 方言指引由 Cappy 26.6.1 提供。

| 运行参数 | 可见的项目入口 | 额外资料 | 使用范围 |
|---|---|---|---|
| `cappy_schema_only` | [表结构组](cappy_schema_only/agent.md) | 无 | Main100 和 ICL20 分别建项目 |
| `cappy` | [语义组](cappy/agent.md) | [业务规则](cappy/playbooks/index.md)、[指标与维度](cappy/metrics/index.md) | Main100 |
| `cappy_semantic` | [语义组](cappy/agent.md) | 使用相同文档，独立建项目 | ICL20 |
| `cappy_question_sql_pairs` | [示例组](cappy_question_sql_pairs/agent.md) | 入口内含 100 组问题与 SQL | 仅 ICL20 |

## 如何在 GitHub 上查阅项目内的链接

文档中的绝对路径以 Cappy 项目为根目录。为保留实验原文，仓库保留这些路径。浏览 GitHub 时可从下表进入相应文件。

| 项目路径 | 仓库中的位置 |
|---|---|
| `/playbooks/` | [全部规则](cappy/playbooks/) · [如何选择事实表](cappy/playbooks/select-fact-table.md) · [库存快照](cappy/playbooks/current-inventory.md) |
| `/metrics/` | [全部指标](cappy/metrics/) · [客单价](cappy/metrics/average-order-value.md) · [同店增长](cappy/metrics/same-store-sales-growth.md) |
| `/tables/` | [25 张表](tables/type=doris/database=internal.retail/schema=internal.retail/) · [全渠道销售](tables/type=doris/database=internal.retail/schema=internal.retail/table=FactSales.md) · [线上销售](tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md) |

返回[实验说明](../README_CN.md)或查看[输入隔离测试](../tests/test_reproduction.py)。
