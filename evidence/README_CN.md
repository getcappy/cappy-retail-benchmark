# 逐题答卷与复核

[English](README.md) · [首页](../README_CN.md) · [实验方法](../METHODOLOGY_CN.md) · [实验报告](../REPORT_CN.md)

本目录保存 2026 年 12 月 31 日的一轮实验。每个文件保存一道题的参考结果和各组答卷。

| 题集 | 组名 | 答卷 |
|---|---|---:|
| [Main100](main100/) | `cappy-raw` 仅表结构、`cappy-sem` 业务语义 | 200 |
| [ICL20](icl20/) | `icl-schema` 仅表结构、`icl-semantic` 业务语义、`icl-pairs` SQL 示例 | 60 |

打开 [q85](main100/q85.json) 对照两组在相同问题上的不同判定。文件中的 `reference` 为参考 SQL 和结果，`arms` 按组列出交付内容 `outputs`、关联查询 `results`、严格判定 `verdict`、分析判定 `analytical_verdict` 和理由 `reason`。大表保留前 100 行和总行数。查询引用仅供关联同一答案中的内容。

[清单](manifest.json)记录实验配置。[校验值](checksums.json)用于发现发布文件的改动。以下命令均为离线操作。

```bash
python3 scripts/reference_results.py
uv run --frozen python scripts/reproduce.py inspect main100 --id 85
uv run --frozen python scripts/reproduce.py inspect icl20 --id 104 --arm icl-pairs
uv run --frozen python scripts/reproduce.py audit
uv run --frozen python scripts/reproduce.py replay
```

要重新评分，请使用[完整的本地运行目录](../RUN.md#run-live)。
