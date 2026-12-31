"""Input and artifact handling shared by benchmark runners."""

import argparse
import gzip
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from benchmarks.text_to_sql.config import REPO_ROOT
from benchmarks.text_to_sql.paths import question_path, run_dir

CLICKHOUSE_BENCHMARK = REPO_ROOT / "fixtures/text_to_sql_benchmark.json"
DORIS_BENCHMARK = REPO_ROOT / "fixtures" / "doris_main100.json"


def add_testset_options(parser):
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--benchmark", type=Path, default=CLICKHOUSE_BENCHMARK)
    parser.add_argument("--ids", help="Comma-separated numeric question IDs.")


def add_runner_options(parser):
    add_testset_options(parser)
    parser.add_argument(
        "--schema", type=Path, default=REPO_ROOT / "fixtures/retail_schema_clickhouse.sql"
    )
    parser.add_argument("--workers", type=int, default=1)


def add_database_option(parser):
    parser.add_argument(
        "--database", choices=("clickhouse", "doris"), default="doris", help="Default: doris."
    )
    parser.set_defaults(benchmark=None)


def default_benchmark(database):
    return DORIS_BENCHMARK if database == "doris" else CLICKHOUSE_BENCHMARK


def load_json(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def questions_for(args):
    if not re.fullmatch(r"[\w-]+", args.run_id):
        raise ValueError("Run ID must contain only letters, numbers, underscores or hyphens")
    questions = load_json(args.benchmark)["questions"]
    if args.ids:
        selected = {int(value) for value in args.ids.split(",")}
        questions = [question for question in questions if question["id"] in selected]
        if len(questions) != len(selected):
            raise ValueError("Unknown or repeated question ID in the benchmark")
    return questions


def run_questions(args: argparse.Namespace, system, config, worker):
    if args.workers < 1:
        raise ValueError("--workers must be positive")
    questions = questions_for(args)
    target = run_dir(args.run_id) / system
    target.mkdir(parents=True, exist_ok=True)
    manifest = target / "input.manifest.json"
    inputs = {
        "benchmark_sha256": digest(args.benchmark),
        "schema_sha256": digest(args.schema),
        "question_ids": [q["id"] for q in questions],
        **config,
    }
    if manifest.exists():
        if load_json(manifest) != inputs:
            raise ValueError("This run ID already has a different input manifest")
    else:
        write_json(manifest, inputs)

    def run_one(question):
        out = question_path(target, question["id"])
        if out.exists():
            return
        raw = target / "evidence" / out.stem
        raw.mkdir(parents=True, exist_ok=True)
        result = worker(question, raw)
        write_json(out, {"question_id": question["id"], **result})
        status = (
            "technical gap"
            if result.get("error")
            else ("SQL failure" if result.get("sql_error") else "captured")
        )
        print(f"{system} {out.stem}: {status}", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run_one, questions))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n")
    tmp.replace(path)
