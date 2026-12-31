# Cappy Retail Benchmark

[简体中文](README_CN.md) · [Reproduction guide](RUN.md) · [Methodology](METHODOLOGY.md) · [Cappy answers](evidence/) · [Published runs](published-runs/)

Cappy Retail Benchmark extends [Cube's Semantic Layer Benchmark](https://github.com/cubedevinc/semantic-layer-benchmark) from evaluating a single generated SQL query to evaluating the final answer delivered by a data analysis agent. It uses Microsoft's Contoso retail data to compare how accurately Cappy Agent answers the same questions with different business contexts.

## Questions

1. How accurately does Cappy Agent answer retail questions when given business context in natural language?
2. Can Cappy Agent learn business conventions from previous questions and SQL examples and apply them to new questions without a separate business glossary?

## Dataset and questions

The benchmark uses Apache Doris. The [loader](scripts/setup_doris.py) starts with [Kaggle Contoso v8](https://www.kaggle.com/datasets/bhanuthakurr/cleaned-contoso-dataset/versions/8), restores 284 missing products from [ContosoRetailDW](https://huggingface.co/datasets/jocapc/ContosoRetailDW/blob/426e359ebcb0b6b90583fec93706bd718bbb6687/DimProduct.zip), and checks that every row in both sales tables joins to a product. The resulting database has 25 tables, 34,326,475 rows and 2,517 products.

| Suite | IDs | Source and purpose |
|---|---|---|
| [Main100](fixtures/doris_main100.json) | q1–q100 | Cube's 100 questions, 20 at each of five difficulty levels, with [corrections to the wording and reference SQL](QUESTION_CHANGES.md). Compares accuracy with and without business rules. |
| [ICL20](fixtures/doris_icl20.json) | q101–q120 | 20 new questions that apply existing conventions and metrics to new tasks. Measures in-context learning (ICL). |

## Experimental design

Each condition runs in a separate [Cappy Agent](https://getcappy.ai/) project with the same database, answer model and tools. Cappy 26.6.1 includes general analysis rules and Doris SQL guidance. Each project's [`agent.md`](contexts/README.md) includes the same five benchmark instructions for clarification, delivery and answer checks. The table shows the documents and number of questions in each condition.

| Context | Documents available to the agent | Main100 | ICL20 |
|---|---|---:|---:|
| Schema | [25 table descriptions](contexts/tables/) with columns, types, grain, keys and relationships | 100 | 20 |
| Schema + business rules | Table descriptions, [playbooks](contexts/cappy/playbooks/) and [metrics](contexts/cappy/metrics/) | 100 | 20 |
| Schema + SQL examples | Table descriptions and [100 Main100 questions with their reference SQL](contexts/cappy_question_sql_pairs/agent.md) | - | 20 |

Only ICL20 uses the example project because it contains Main100's reference SQL. Each Main100 question runs under two conditions and each ICL20 question under three. A full run yields **100 × 2 + 20 × 3 = 260 answers**.

### Execution and scoring

1. **Agent answer.** Each question starts a fresh chat with account memory disabled. Cappy Agent can read the project's documents, issue read-only queries and deliver text, tables, charts or files. It has no access to the current question's reference SQL or reference result.
2. **Reference result.** The benchmark independently executes the reference SQL on Doris and saves the result outside the agent's project for scoring.
3. **Grading.** The [scorer](benchmarks/text_to_sql/scorer.py) compares complete results where possible. It gives the judge the question, reference SQL, result evidence and the answer visible to the user.

Each pass rate uses the number of questions in that condition as its denominator.

| Metric | Pass criteria |
|---|---|
| Strict | Rows match. Different column names, a different column order or extra columns are acceptable when the requested fields have the same meaning and values. |
| Analytical | Includes all Strict passes and accepts equivalent representations. For example, 0.125 and 12.5% express the same growth rate. |

## Verify the published results

Run `python3 scripts/reference_results.py` to recount all five conditions offline. The [260 published answers](evidence/) used a Cappy 26.6.1 candidate backend. See the [run report](REPORT.md).

## Quickstart

The launcher uses **Cappy 26.6.1** and **Apache Doris 4.1.5**. See the [runtime details](METHODOLOGY.md#runtime).

### Prerequisites

- Bash and Docker Compose v2 or later with Linux containers on ARM64 or x86-64.
- About 10 GiB of Docker memory and 15 GB of free disk space. The first run downloads images, Cappy, dependencies and data.
- A DeepSeek API key. The default judge also requires a Kimi API key.

### Run a full benchmark

Set the required variables in a local `.env` file at the repository root or export them in your shell. Both configurations use DeepSeek Flash to answer questions. Choose one command. **Each invocation generates and grades a new batch using paid model APIs.**

| Judge | Required variables | Command |
|---|---|---|
| Kimi K3.2 Flash (reference configuration) | `DEEPSEEK_API_KEY`, `KIMI_API_KEY` | `bash run.sh --full` |
| DeepSeek Flash | `DEEPSEEK_API_KEY` only | `bash run.sh --full --judge-model deepseek-flash` |

The second configuration uses the same model for answering and grading. Report the judge alongside the scores and keep results from different judges separate.

The [launcher](run.sh) starts two containers, Doris and Cappy. The [benchmark script](scripts/compose_benchmark.py) loads the data, creates the projects, collects answers, grades them and writes the report. It runs the five conditions sequentially with four workers per condition. Temporary containers are removed on exit. Downloads and run outputs are retained. See the [reproduction guide](RUN.md) for manual setup, caching and troubleshooting.

### Output layout

Each invocation writes its report and records under `runs/compose/<batch>/`.

| Path | Contents |
|---|---|
| `report.md` | Answer model, judge, pass rates, elapsed times and failures |
| `scores.csv` | Question ID, question, condition, both verdicts, rationale and judge model |
| `<suite>-<profile>/` | Run settings, reference results, candidate answers and scores |

## Reference results

On December 31, 2026, DeepSeek Flash answered the questions and Kimi K3.2 Flash graded them. Each entry shows passes divided by scored questions.

| Suite | Context | Strict | Analytical |
|---|---|---:|---:|
| Main100 | Schema | 54/100 | 70/100 |
| Main100 | Schema + business rules | 67/100 | 92/100 |
| ICL20 | Schema | 14/20 | 14/20 |
| ICL20 | Schema + business rules | 17/20 | 20/20 |
| ICL20 | Schema + SQL examples | 20/20 | 20/20 |

Main100 and ICL20 use the same retail database. The ICL20 example project contains verified questions and reference SQL from Main100. See the [methodology and limitations](METHODOLOGY.md) and [per-question evidence](evidence/).

## License

The code follows the upstream [MIT license](LICENSE). The datasets remain subject to the terms of their respective sources.
