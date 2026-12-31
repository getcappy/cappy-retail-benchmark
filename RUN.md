# Cappy Retail Benchmark

[Home](README.md) · [中文运行指南](RUN_CN.md) · [Live runs](#run-live) · [Methodology](METHODOLOGY.md)

## Docker Compose

The launcher pins Cappy 26.6.1 and Apache Doris 4.1.5. Run `python3 scripts/reference_results.py` to check the published scores offline. See [runtime details](METHODOLOGY.md#runtime).

Use Docker Compose v2 with Linux containers on ARM64 or x86-64. Reserve 10 GiB of
Docker memory and 15 GB of free disk space. Set the keys in your shell or
in a local `.env` file in the repository root. Choose one configuration.

[Compose](compose.yaml) caps the Doris container at 8 GiB and sets the backend
process limit to 60% of visible memory. The disposable server uses one pipeline
task per query and allows spilling to disk. Each condition runs four
answers concurrently. Connecting to an existing database leaves its global
query settings unchanged.

| Judge | Required variables | Command |
|---|---|---|
| Kimi K3.2 Flash (reference) | `DEEPSEEK_API_KEY` and `KIMI_API_KEY` with Kimi Coding Responses access | `bash run.sh --full` |
| DeepSeek Flash | Only `DEEPSEEK_API_KEY` | `bash run.sh --full --judge-model deepseek-flash` |

Both runs use DeepSeek Flash to answer questions. Main100 runs twice
(100 questions × 2 conditions) and ICL20 runs three times (20 × 3), for
260 paid answers plus grading per invocation. The report and CSV identify
the judge. Compare results within each judge configuration.

Outputs in `runs/compose/<batch>/` include `report.md` and per-question verdicts in `scores.csv`.
Keep the raw responses private. The stack is removed at exit. Starting again
creates a new batch and incurs new usage.

The [launcher](run.sh) starts a single Doris service and explicitly runs
[compose_benchmark.py](scripts/compose_benchmark.py) in the Cappy container.
The server and benchmark have separate Linux identities. Only the benchmark
can traverse the directory containing the question bank, reference SQL and scores.
The server receives its own DeepSeek connection through Cappy's API. The two
containers share loopback. Each batch uses a separate Compose project with
temporary host ports bound to 127.0.0.1.

If downloads are restricted, use the archive names in [database setup](#prepare-a-local-database).
The same cache accepts an official `cappy-26.6.1-linux-arm64.tar.gz` or
`cappy-26.6.1-linux-x64.tar.gz`. If `runs/setup-cache/wheels/` exists, the
installer uses that directory exclusively. Supply the full set of Linux
Python 3.11 wheels for the container architecture. Hash verification stays enabled.
If setup fails, review the terminal error and the batch directory before rerunning.

## Manual setup

Use the following steps to keep a persistent database or run individual
projects. They require Python 3.11 and
[uv](https://docs.astral.sh/uv/). Start at the repository root.

```bash
uv sync --locked
```

### Prepare a local database

Start Docker with Compose v2. The Doris container has an 8 GiB memory limit.
Allow extra memory for the Docker VM and other workloads, stop unused
containers, and reserve at least 10 GB of free disk.

```bash
uv run --frozen python scripts/reproduce.py setup
uv run --frozen python scripts/reproduce.py verify
```

Setup downloads and verifies [Kaggle Contoso v8](https://www.kaggle.com/datasets/bhanuthakurr/cleaned-contoso-dataset)
and an [original product export](https://huggingface.co/datasets/jocapc/ContosoRetailDW).
The hashes and expected row counts are in [the data manifest](fixtures/doris_data.json).
If downloads are restricted, put the two pinned archives in
`runs/setup-cache/contoso-v8.zip` and `runs/setup-cache/DimProduct.zip`.
Setup restores the 284 missing products, loads 25 tables and verifies
34,326,475 rows, 2,517 distinct products and control totals.

For manual runs, [compose.yaml](compose.yaml) publishes Doris on 127.0.0.1,
using 19030 for SQL and 18040 for data loading. To change the host ports,
edit the defaults in `ports` or set `DORIS_SQL_HOST_PORT` and
`DORIS_LOAD_HOST_PORT` before setup. Setup reads the actual Docker port mappings.
Setup uses
the image's local administrator for provisioning and writes a generated
read-only account to `runs/doris.env`. Keep it private. Resume setup by running
the same command. Use `docker compose stop` and `docker compose start` to pause
and resume the instance. Removing the container deletes the local database.
For an existing database, skip setup and supply the `DORIS_*` variables
from `.env.example`. Exported variables take precedence over `runs/doris.env`,
then `.env`.

### Run live

Kimi K3.2 Flash (`k3.2-flash`) is the default judge for new runs,
standalone rejudging and `score_run.py`. Pass `--judge-model k3.1-pro`
to use the previous judge or resume an existing K3.1 Pro run.
To regrade a local Doris run with Kimi K3.2 Flash, replace the source
directory in this example with the original run directory.

```bash
uv run --frozen python scripts/reproduce.py rejudge runs/ORIGINAL_RUN_ID \
  --run-id main100-k32-flash
```

This uses the current rubric and calls only the judge. It requires the
original reference and candidate files and matching question and schema hashes.
It copies the inputs to `runs/main100-k32-flash/` and stores new scores
and a summary there. Repeat the same command to resume. Published verdict
archives support offline replay only.

Provide `KIMI_API_KEY` in your environment or private `.env`. Optional DeepSeek Flash
judging and DeepSeek generation use `DEEPSEEK_API_KEY`. For Cappy, follow the [installation guide](https://getcappy.ai/en/docs/deployment#manual-installation),
start a local instance with DeepSeek Flash enabled and sign in. Use a dedicated
benchmark account. The runner temporarily disables persistent memory and
restores the previous setting after the batch. Run `uv run --frozen python scripts/cappy_login.py` to authorize a local benchmark session in `runs/cappy-auth.json`, or supply a session via
`~/.cappy/auth.json`, `CAPPY_TOKEN` or `--auth-file PATH` on init and run.

```bash
uv run --frozen python scripts/reproduce.py init cappy
uv run --frozen python scripts/reproduce.py init cappy_schema_only
uv run --frozen python scripts/reproduce.py init cappy_semantic
uv run --frozen python scripts/reproduce.py init cappy_question_sql_pairs
uv run --frozen python scripts/reproduce.py run main100 cappy --ids 1
uv run --frozen python scripts/reproduce.py run icl20 all --ids 101
```

Each init creates a fresh built-in project on localhost:5005. Use
`--url http://127.0.0.1:PORT` for another local instance, or `--name NAME` to
create another project. Only the selected profile and shared table documents
are uploaded. The read-only database password is passed as a project
environment variable. Cappy must be able to reach the configured Doris host.
The latest initialized project for each profile is recorded in
`runs/project-<profile>.json`. To use an existing matching project, pass
`--project ID --url URL` to run. The runner checks the read workspace before
and after collection.

Use the same commands without `--ids` for full runs. These make paid model
calls. Run them sequentially on the same instance and data snapshot.
With DeepSeek Flash answering and Kimi grading, use `run icl20 all` to run
and report the three ICL projects in order, each with its own run ID.
For a single ICL project, replace `all` with the profile name. Specify the
individual profile when resuming a run or supplying a project ID.
The judge receives the question, schema, grading rules, reference SQL and
result evidence, and the delivered candidate answer and supporting data.

```bash
uv run --frozen python scripts/reproduce.py run main100 cappy
uv run --frozen python scripts/reproduce.py run icl20 all
```

For a paired Main100 comparison initialize a separate schema-only project
and run it on the same data, answer model and judge as the semantic project.
Use a fresh project for each suite, including when a profile is reused.

```bash
uv run --frozen python scripts/reproduce.py init cappy_schema_only --name main100-schema
uv run --frozen python scripts/reproduce.py run main100 cappy_schema_only
uv run --frozen python scripts/reproduce.py init cappy_schema_only --name icl20-schema
```

The three conditions share the same 25 physical table descriptions, grain,
keys, schemas and relationships. The table files omit sample records, default
time hints and the business rules for choosing a sales table. All profiles
share five benchmark instructions in [`agent.md`](contexts/README.md) for clarification,
delivery and verification. Cappy supplies the general analysis and dialect rules. The question
and SQL example profile is blocked on Main100 to avoid exposing the answers.

Run individual ICL projects with these commands.

```bash
uv run --frozen python scripts/reproduce.py run icl20 cappy_schema_only
uv run --frozen python scripts/reproduce.py run icl20 cappy_semantic
uv run --frozen python scripts/reproduce.py run icl20 cappy_question_sql_pairs
```

- [Main100](fixtures/doris_main100.json) contains 100 reviewed questions. See the
  [revision ledger](QUESTION_CHANGES.md) for every wording and business-logic change.
  [ICL20](fixtures/doris_icl20.json) covers 20 transfer questions, numbered 101–120.
- Main100 uses either Table Schema Only (`cappy_schema_only`) or
  Table Schema + Semantics (`cappy`) with metrics and playbooks.
- ICL20 runs Table Schema Only (`cappy_schema_only`), Table Schema +
  Semantics (`cappy_semantic`, the same documents as Main100's `cappy`
  in a separate project), then Table Schema + Question-SQL Pairs
  (`cappy_question_sql_pairs`) with 100 main-set examples.
- Each run generates its own reference result, collects fresh answers,
  scores them using the selected judge and saves the summary and evidence under
  `runs/<run-id>/`. The default is one worker. Set `run --workers N`
  to use up to N concurrent calls per collection and grading phase.
  The model receives only the question and its allowed context.
  The collector includes CSV and Parquet exports listed in the conversation
  menu as well as inline file links. It checks the export record and available
  size metadata. The scorer reads all rows before preparing judge previews.
  Use a new run ID for each repeat. Use `--run-id ID` with the same inputs to
  resume an interrupted run. On resume, the scorer retries missing scores
  and questions excluded with `judge_error`. It keeps existing passes and
  failures and archives failed attempts in
  `runs/<run-id>/scoring/<system>/failed-attempts/`.
  Missing or excluded scores still prevent publication.
- The shared `analytical-v10` judge accepts a complete, supported answer under
  a clearly stated interpretation of an ambiguous question, even when the
  answer also presents another interpretation first. Explicit constraints
  still apply. A count cannot replace a requested list. Strict remains a
  reference comparison.
- The scorer compares all captured rows of native paginated tables, SQL
  tables and supported exports before preparing previews. For other charts
  the judge considers only the displayed fields. For complete tables and
  exports, `full_match` verifies the reference columns by name.
  For renamed columns, `values_match` reports a unique
  mapping with matching whole rows, including duplicates and required order.
  For unordered results, `numeric_match` also accepts tiny floating-point
  drift in directly projected SUM and AVG measures with matching keys.
  `display_match` checks all unordered rows after an explicit two-column
  text concatenation or rounding of a SUM or AVG in the candidate SQL.
  The judge still checks meanings and required precision.
  `incomplete` indicates a missing or truncated capture. `mismatch`
  reports differences in comparable values or positions, including the
  number of unmatched rows. `unverified` is neutral. A different result
  grain, for example, may require a separate business judgment.
  `partial_values` can confirm a subset of numeric columns jointly across
  all rows, without establishing identities or a complete match.
  For partitioned rankings, `grouped_match` verifies all rows in rank order
  within each group, allowing the display precision specified by outer
  `ROUND` expressions in the reference SQL. The judge separately checks
  any requested order between groups, mapped meanings, units and conflicting
  claims. No signal assigns a verdict by itself. Use a fresh run ID when
  changing judge protocols. Offline replay preserves the original verdicts.


### Compare with reference runs

After your experiment, compare results on matching suites and conditions with
the [reference answers](evidence/). These optional commands read stored records
and do not generate new answers.

```bash
python3 scripts/reference_results.py
uv run --frozen python scripts/reproduce.py replay
```

See the [methodology](METHODOLOGY.md)
for differences in conditions and denominators.
