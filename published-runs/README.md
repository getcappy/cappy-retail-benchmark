# Published runs

[Cappy report](../REPORT.md) · [Report in Chinese](../REPORT_CN.md) · [Cappy answers by question](../evidence/)

The main report covers the 260 Cappy answers from December 31. The archive also includes 1,200 Codex answers from separate single-query experiments.

| Run | Dataset | Conditions | Answers |
|---|---|---|---:|
| [2026-12-31 Cappy](2026-12-31-full/main100/) | Main100 · Doris | Schema only, business rules | 200 |
| [2026-12-31 Cappy](2026-12-31-full/icl20/) | ICL20 · Doris | Schema only, business rules, SQL examples | 60 |
| [2026-12-25 Codex](2026-12-25-codex/doris/) | Main100 · Doris | GPT-6.3 Astra and DeepSeek Flash, each with and without business rules | 400 |
| [2026-12-25 Codex](2026-12-25-codex/clickhouse/) | Original 100 · ClickHouse | Two models, one schema-only run and three independent semantic runs per model | 800 |

## Reading the archive

For each question, open the same filename in the system directory for the answer, in `scoring/<system>/` for both verdicts and the judge's rationale, and in `reference/` for the reference SQL and results.

- **Cappy on Doris.** DeepSeek Flash answered the questions and Kimi K3.2 Flash graded them. The [manifest](../evidence/manifest.json) maps the five conditions to their project contexts.
- **Codex on Doris.** The Astra condition with business rules uses answers collected on December 22.
- **Codex on ClickHouse.** Kimi graded answers under the original Cube rubric. All three rounds share one [reference directory](2026-12-25-codex/clickhouse/reference/). Only the first round includes schema-only answers. Each condition excludes q33 from scoring because the reference query timed out.

Result previews contain up to 100 rows. ClickHouse row counts reflect the original capture limit. The archive omits credentials, session IDs, raw chat and tool traces, and judge requests. SQL errors are summarized. Git ignores the local `runs/` directory.

## Offline reports

Run these commands at the repository root after installing the dependencies. The first command reports both metrics. The `report_run.py` commands default to Analytical. Add `--metric verdict` to report Strict.

```bash
python3 scripts/reference_results.py
uv run --frozen python scripts/report_run.py --runs-root published-runs/2026-12-31-full --run-id main100 --benchmark fixtures/doris_main100.json
uv run --frozen python scripts/report_run.py --runs-root published-runs/2026-12-31-full --run-id icl20 --benchmark fixtures/doris_icl20.json
uv run --frozen python scripts/report_run.py --runs-root published-runs/2026-12-25-codex --run-id doris --benchmark fixtures/doris_main100.json
for round in 1 2 3; do
  uv run --frozen python scripts/report_run.py --runs-root published-runs/2026-12-25-codex/clickhouse --run-id "round-$round" --benchmark fixtures/text_to_sql_benchmark.json
done
```
