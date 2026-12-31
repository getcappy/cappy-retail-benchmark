# Business context raised Cappy's Analytical pass rate from 70% to 92% on Main100

[简体中文](REPORT_CN.md) · [Benchmark](README.md) · [Methods](METHODOLOGY.md) · [Published answers](evidence/)

**December 31, 2026** · Cappy 26.6.1 pre-release build · Apache Doris 4.1.5 · DeepSeek Flash · Kimi K3.2 Flash

## Abstract

We measured how often Cappy answered retail questions correctly when given table descriptions, written business rules, or worked SQL examples. On Main100, adding business rules turned 23 failures into passes and one pass into a failure. The net gain was **22 percentage points** on Analytical and **13 points** on Strict.

On ICL20, the schema-only project passed 14 of 20 questions. Both business rules and verified SQL examples raised the Analytical count to 20. The example project also passed all 20 Strict checks. These results describe one run on one database.

## 1. Experimental design

### 1.1 Data and questions

The [Doris loader](scripts/setup_doris.py) restores 284 missing products in the Contoso retail dataset and checks that both sales tables join to the product dimension without losing rows. The resulting database has 25 tables, 34,326,475 rows and 2,517 products.

[Main100](fixtures/doris_main100.json) adapts the [Cube Semantic Layer Benchmark](https://github.com/cubedevinc/semantic-layer-benchmark). The [revision ledger](QUESTION_CHANGES.md) documents changes to the wording or reference logic of 35 questions. [ICL20](fixtures/doris_icl20.json) contains 20 additional tasks that apply existing conventions to new questions on the same data.

### 1.2 Conditions and scoring

Each condition used a separate project with the same 25 table descriptions and five project instructions. The semantic projects also received [playbooks](contexts/cappy/playbooks/) and [metric definitions](contexts/cappy/metrics/). The example project received [100 Main100 question–SQL pairs](contexts/cappy_question_sql_pairs/agent.md). It ran only on ICL20 to keep test answers out of the examples.

Each question started a fresh chat with account memory disabled. Cappy could issue multiple read-only queries. Reference SQL ran separately, and every condition for a given question used the same reference output. The [scorer](benchmarks/text_to_sql/scorer.py) checked comparable full results and supplied the judge with the delivered answer and associated evidence.

**Strict** checks row-level agreement, allowing equivalent columns and small numeric differences. **Analytical**, the primary metric, also accepts supported business-equivalent answers. All 260 answers counted, with no exclusions or retries.

## 2. Results

### 2.1 Pass rates

| Suite | Context | Strict | Analytical | Analytical 95% interval |
|---|---|---:|---:|---:|
| Main100 | Schema only | 54/100 | 70/100 | 60.4–78.1% |
| Main100 | Schema + business rules | 67/100 | 92/100 | 85.0–95.9% |
| ICL20 | Schema only | 14/20 | 14/20 | 48.1–85.5% |
| ICL20 | Schema + business rules | 17/20 | 20/20 | 83.9–100% |
| ICL20 | Schema + SQL examples | 20/20 | 20/20 | 83.9–100% |

The intervals use the Wilson method. They describe sampling uncertainty under a binomial model. They do not measure variation across repeated runs.

### 2.2 Main100 by difficulty

Each tier contains 20 questions. The largest Analytical gain came on complex questions, with eight additional passes.

| Tier | Schema only | With business rules | Change in passes |
|---|---:|---:|---:|
| Simple | 20/20 | 20/20 | 0 |
| Medium | 15/20 | 19/20 | +4 |
| Complex | 12/20 | 20/20 | +8 |
| Advanced | 11/20 | 14/20 | +3 |
| Expert | 12/20 | 19/20 | +7 |

### 2.3 Paired comparisons

On Main100, 69 questions passed Analytical under both conditions and seven failed under both. Of the 24 that changed, 23 improved and only [q85](evidence/main100/q85.json) regressed. Strict gained 21 passes and lost eight. Two-sided exact McNemar tests give *p* = 0.000003 for Analytical and *p* = 0.024 for Strict.

On ICL20, both enriched projects recovered the same six Analytical failures. The semantic project missed three Strict checks, [q106](evidence/icl20/q106.json), [q109](evidence/icl20/q109.json) and [q113](evidence/icl20/q113.json). The example project passed all three.

### 2.4 Query volume and elapsed time

| Suite | Context | SQL calls | Median answer time | Batch time |
|---|---|---:|---:|---:|
| Main100 | Schema only | 539 | 11.2 s | 565.9 s |
| Main100 | Schema + business rules | 461 | 11.1 s | 591.3 s |
| ICL20 | Schema only | 122 | 15.3 s | 99.0 s |
| ICL20 | Schema + business rules | 95 | 12.1 s | 76.9 s |
| ICL20 | Schema + SQL examples | 62 | 8.7 s | 62.9 s |

The run used four concurrent workers per condition. Answer time spans the user question through the last assistant message. Batch time includes overlapping collection and grading, excluding setup and reference generation. SQL counts include failed attempts. These timing and usage summaries come from the local run logs. The public answers contain only the queries associated with delivered results.

## 3. What changed in the answers

- **Sales scope.** On [q29](evidence/main100/q29.json), the schema-only answer reported a 0.17% holiday lift using all channels. The semantic project followed the default online-sales rule and reported 0.03%.
- **Ranking precision.** On [q85](evidence/main100/q85.json), the semantic project ranked stores after rounding attainment rates. The resulting ties changed which stores made the list. The schema-only result passed Analytical.
- **Inventory snapshots.** On [q101](evidence/icl20/q101.json), one global snapshot yielded a shortfall of 89,391 units. Both enriched projects selected the latest observation for each store–product pair and found 1,904,614 units.

## 4. Reproducing the counts

Run `python3 scripts/reference_results.py` from the repository root to recount the five conditions directly from the [120 question files](evidence/). No API credentials or database are required. For integrity checks and fresh runs, see the [run guide](RUN.md) and [experiment manifest](evidence/manifest.json).
