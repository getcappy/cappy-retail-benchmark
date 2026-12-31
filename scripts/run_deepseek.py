"""Run a single-SQL baseline through codex exec and execute its candidate SQL."""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchmarks.text_to_sql.config import REPO_ROOT
from benchmarks.text_to_sql.doris_client import CONNECTION_ERROR_CODES
from benchmarks.text_to_sql.doris_client import make_client as make_doris_client
from benchmarks.text_to_sql.runners.deepseek import MODEL, PROVIDERS, execute, generate, system_name
from benchmarks.text_to_sql.testset import (
    add_database_option,
    add_runner_options,
    default_benchmark,
    digest,
    run_questions,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_runner_options(parser)
    parser.add_argument("--semantic", type=Path)
    parser.add_argument("--model", choices=PROVIDERS, default=MODEL)
    add_database_option(parser)
    parser.add_argument("--timeout", type=int, default=180)
    parser.set_defaults(schema=None)
    args = parser.parse_args()
    args.benchmark = args.benchmark or default_benchmark(args.database)
    key_name = PROVIDERS[args.model][2]
    if not os.environ.get(key_name):
        parser.error(f"Set {key_name}")
    if args.schema is None:
        args.schema = REPO_ROOT / "fixtures" / f"retail_schema_{args.database}.sql"
    schema = args.schema.read_text(encoding="utf-8")
    semantic = args.semantic.read_text(encoding="utf-8") if args.semantic else None
    doris_client = None
    if args.database == "doris":
        doris_client = make_doris_client()

    def collect(question, evidence):
        result = generate(
            question["question"], schema, semantic, args.database, evidence, args.timeout,
            model=args.model,
        )
        if "sql" not in result:
            return result
        try:
            rows, columns, exec_ms = execute(result["sql"], doris_client)
        except Exception as error:
            if getattr(error, "errno", None) in CONNECTION_ERROR_CODES:
                return {**result, "error": {"kind": "infrastructure", "message": str(error)}}
            return {**result, "sql_error": str(error)}
        return {
            **result,
            "rows": rows,
            "columns": columns,
            "row_count": len(rows),
            "capture": "complete",
            "latency_ms_exec": exec_ms,
        }

    run_questions(
        args,
        system_name(args.model),
        {
            "semantic_sha256": digest(args.semantic) if args.semantic else None,
            "model": args.model,
            "cli": "codex exec",
            "database": args.database,
        },
        collect,
    )


if __name__ == "__main__":
    main()
