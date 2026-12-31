# Experimental design and limitations

[简体中文](METHODOLOGY_CN.md) · [Home](README.md) · [Results](REPORT.md) · [Answers](evidence/)

## Questions and projects

Main100 runs the same 100 questions in two independent projects. Both can read 25 table descriptions. The semantic project also has business rules, metrics and dimensions. The [revision ledger](QUESTION_CHANGES.md) lists nine wording-only changes, 21 reference-logic changes and five changes to both.

ICL20 uses three fresh projects for 20 transfer questions. Only the example project sees 100 verified Main100 question and SQL pairs. The runner checks for exact matches between visible documents and the current suite's questions or reference SQL. The two suites can share business definitions and similar tasks. See [project contents](contexts/).

Each question starts a fresh conversation with account memory disabled. Cappy's system prompt covers scope, grain, thresholds, ranking precision, joins and result validation. It selects SQL dialect guidance by connection type. Main100 informed the general analysis rules.

All five projects share five benchmark instructions in the `Answering questions` section of [`agent.md`](contexts/README.md). These cover ambiguity, direct delivery of complete results, table pagination and file export, successful display, and consistency between text and results. Other sections provide project-specific navigation or SQL examples. ICL20 measures transfer on the same database using reviewed examples. Accuracy may differ for other datasets and unverified SQL.

## Runtime

The launcher uses the official Cappy 26.6.1 Linux package and Apache Doris 4.1.5. It selects the ARM64 or x64 archive and verifies its SHA-256 checksum before extraction.

The five published conditions ran on a pre-release build of Cappy 26.6.1 with the same analysis rules and Doris guidance as the release. The [manifest](evidence/manifest.json) records the actual backend file hash, question sets, project contexts and judge instructions. Model updates and sampling can affect fresh scores.

## Execution and scoring

On December 31, 2026, DeepSeek Flash answered each condition once and Kimi K3.2 Flash graded each answer under `analytical-v10`. Apache Doris 4.1.5 served 34,326,475 rows in 25 tables. Projects had read-only SQL access. Reference SQL ran outside Cappy, and every condition for a given question used identical reference results.

The [scorer](benchmarks/text_to_sql/scorer.py) checks complete, comparable results and supplies the judge with delivered answers and result evidence. Strict checks row correspondence, column meanings and values. Analytical also accepts equivalent business representations. Each question contributes one scored answer per condition. Grading failures may be retried on the original answer. Only an interrupted stream without any delivery permits a single answer retry. This run had no exclusions or retries.

Both the semantic and example conditions achieved 20/20 Analytical on ICL20. Several questions share business conventions and there are only 20 questions. Inspect [individual answers](evidence/icl20/) to compare verdicts. Public previews contain at most 100 rows plus the full row count. A full row-level review requires executing the queries again.
