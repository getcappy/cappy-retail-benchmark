# What the agent can read

[简体中文](README_CN.md) · [Benchmark](../README.md) · [Project initialization](../benchmarks/text_to_sql/projects.py)

Each project contains a profile and [25 shared table descriptions](tables/type=doris/database=internal.retail/schema=internal.retail/). The [runner](../scripts/reproduce.py) verifies the files in Cappy's read workspace before and after collecting answers. The two README files in this directory are for readers only.

The three entry files share an identical [`Answering questions`](cappy_schema_only/agent.md#answering-questions) section with five benchmark instructions. Other content varies by condition. Cappy 26.6.1 supplies general analysis rules and selects SQL dialect guidance by connection type.

| Profile | Entry point | Additional material | Evaluation |
|---|---|---|---|
| `cappy_schema_only` | [Schema](cappy_schema_only/agent.md) | None | Separate Main100 and ICL20 projects |
| `cappy` | [Business context](cappy/agent.md) | [Playbooks](cappy/playbooks/) and [metrics](cappy/metrics/) | Main100 |
| `cappy_semantic` | [Business context](cappy/agent.md) | Same documents in a separate project | ICL20 |
| `cappy_question_sql_pairs` | [SQL examples](cappy_question_sql_pairs/agent.md) | 100 Main100 questions and reference queries | ICL20 only |

Absolute paths inside the archived documents refer to the Cappy project root. Use these links when browsing GitHub.

- `/playbooks/` contains the [fact table guide](cappy/playbooks/select-fact-table.md) and [inventory snapshot rules](cappy/playbooks/current-inventory.md).
- `/metrics/` defines [average order value](cappy/metrics/average-order-value.md) and [same-store growth](cappy/metrics/same-store-sales-growth.md).
- `/tables/` describes [all-channel sales](tables/type=doris/database=internal.retail/schema=internal.retail/table=FactSales.md) and [online sales](tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md).
