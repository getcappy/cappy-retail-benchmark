"""Execute each question's reference SQL and save complete reference rows."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
from functools import partial

from mysql.connector import Error as DorisError
from rich.console import Console
from rich.progress import Progress

from benchmarks.text_to_sql.clickhouse_client import ClickHouseError, make_client
from benchmarks.text_to_sql.doris_client import make_client as make_doris_client
from benchmarks.text_to_sql.paths import ensure, question_path, reference_dir
from benchmarks.text_to_sql.testset import (
    add_database_option,
    add_testset_options,
    default_benchmark,
    load_json,
    questions_for,
    write_json,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    add_testset_options(parser)
    add_database_option(parser)
    args = parser.parse_args(argv)
    args.benchmark = args.benchmark or default_benchmark(args.database)

    console = Console()
    questions = questions_for(args)
    out_dir = ensure(reference_dir(args.run_id))
    if args.database == "doris":
        execute = make_doris_client().execute
    else:
        execute = partial(make_client().execute, row_cap=sys.maxsize)

    failures = []
    with Progress() as progress:
        task = progress.add_task("reference", total=len(questions))
        for q in questions:
            out_path = question_path(out_dir, q["id"])
            if out_path.exists():
                saved = load_json(out_path)
                if saved.get("sql") != q["expected_sql"]:
                    raise ValueError(
                        f"Reference SQL changed for {out_path.stem}. Use a new run ID."
                    )
                if not saved.get("error"):
                    progress.advance(task)
                    continue
            rec: dict = {
                "question_id": q["id"],
                "sql": q["expected_sql"],
                "rows": None,
                "columns": None,
                "row_count": None,
                "exec_ms": None,
                "error": None,
            }
            try:
                res = execute(q["expected_sql"])
                rec["rows"] = res.rows
                rec["columns"] = res.columns
                rec["row_count"] = len(res.rows)
                rec["exec_ms"] = res.exec_ms
                rec["capture"] = "complete"
            except (ClickHouseError, DorisError) as exc:
                rec["error"] = str(exc)
                failures.append(out_path.stem)
            write_json(out_path, rec)
            progress.advance(task)

    if failures:
        console.print(f"[red]Reference failed for {', '.join(failures)}. Resume this run.[/red]")
        return 1
    console.print(f"[green]Reference pass done: {out_dir}[/green]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
