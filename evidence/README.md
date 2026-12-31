# Published answers

[简体中文](README_CN.md) · [Home](../README.md) · [Methods](../METHODOLOGY.md) · [Report](../REPORT.md)

This directory contains one run from December 31, 2026. Each file groups the reference result and all answers to one question.

| Suite | Conditions | Answers |
|---|---|---:|
| [Main100](main100/) | `cappy-raw` schema only, `cappy-sem` business rules | 200 |
| [ICL20](icl20/) | `icl-schema` schema only, `icl-semantic` business rules, `icl-pairs` SQL examples | 60 |

Open [q85](main100/q85.json) to compare two different decisions on the same question. Each file includes a shared `reference` with SQL and results. Under `arms`, inspect the delivered `outputs`, associated query `results`, Strict `verdict`, `analytical_verdict` and `reason`. Large tables show the first 100 rows and the full row count. Query IDs link content within a single answer.

See the [manifest](manifest.json) for run settings and [checksums](checksums.json) for file integrity. The following commands work offline after dependencies are installed.

```bash
python3 scripts/reference_results.py
uv run --frozen python scripts/reproduce.py inspect main100 --id 85
uv run --frozen python scripts/reproduce.py inspect icl20 --id 104 --arm icl-pairs
uv run --frozen python scripts/reproduce.py audit
uv run --frozen python scripts/reproduce.py replay
```

Regrading requires a [complete local run directory](../RUN.md#run-live).
