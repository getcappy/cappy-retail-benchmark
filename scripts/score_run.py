"""Score saved runner outputs with the shared Analytical rubric."""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
import tempfile
from collections.abc import Callable
from dataclasses import asdict
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rich.console import Console
from rich.progress import Progress

from benchmarks.text_to_sql.paths import question_path, reference_dir, run_dir, scoring_dir
from benchmarks.text_to_sql.scorer import (
    ANALYTICAL_PROTOCOL,
    JUDGE_MODEL,
    JUDGE_MODELS,
    KIMI_JUDGE_MODELS,
    JudgeOutcome,
    ScoreResult,
    _call_judge_with_retry,
    score_one,
)
from benchmarks.text_to_sql.testset import (
    add_runner_options,
    digest,
    load_json,
    questions_for,
    write_json,
)

SYSTEM_PREFIXES = ("deepseek_flash", "cappy", "claude_", "codex_")


def _system_dir(run_id: str, system: str) -> Path:
    path = run_dir(run_id) / system
    if Path(system).name != system or system in (".", "..") or not path.is_dir():
        raise ValueError(f"Invalid system directory: {system}")
    return path


def _archive_judge_error(score_path: Path, request_dir: Path) -> None:
    # Keep the old score in place until write_json atomically replaces it.
    history = score_path.parent / "failed-attempts" / score_path.stem
    history.mkdir(parents=True, exist_ok=True)
    attempt = Path(tempfile.mkdtemp(dir=history))
    (attempt / score_path.name).write_bytes(score_path.read_bytes())
    if request_dir.exists():
        request_dir.rename(attempt / "requests")


async def _score_one_async(
    sem: asyncio.Semaphore,
    *,
    question: str | dict,
    schema_text: str,
    reference: dict,
    candidate: dict,
    judge: Callable[[str], JudgeOutcome | None],
) -> ScoreResult:
    async with sem:
        return await asyncio.to_thread(
            score_one,
            question=question,
            schema_text=schema_text,
            reference=reference,
            candidate=candidate,
            judge=judge,
        )


async def main_async(args) -> int:
    key_env = {"deepseek-flash": "DEEPSEEK_API_KEY"}.get(args.judge_model)
    if args.judge_model in KIMI_JUDGE_MODELS:
        key_env = "KIMI_API_KEY"
    if key_env and not os.environ.get(key_env):
        raise ValueError(f"Set {key_env}")
    if args.workers < 1:
        raise ValueError("--workers must be positive")
    console = Console()
    schema_text = args.schema.read_text(encoding="utf-8")
    questions = questions_for(args)
    root = run_dir(args.run_id)
    ref_dir = reference_dir(args.run_id)
    systems = args.system or [
        path.name for path in sorted(root.iterdir())
        if path.is_dir() and path.name.startswith(SYSTEM_PREFIXES)
    ]
    if not systems:
        raise ValueError("No runner outputs were selected")

    tasks = []
    sem = asyncio.Semaphore(args.workers)
    input_hashes = {
        "benchmark_sha256": digest(args.benchmark),
        "schema_sha256": digest(args.schema),
    }
    for system in systems:
        source = _system_dir(args.run_id, system)
        manifest = source / "input.manifest.json"
        if manifest.exists():
            inputs = load_json(manifest)
            if any(inputs[key] != value for key, value in input_hashes.items()):
                raise ValueError(f"{system} was collected with different inputs")
        out_dir = scoring_dir(args.run_id, system)
        for question in questions:
            qid = question["id"]
            out_path = question_path(out_dir, qid)
            request_dir = out_dir / "requests" / out_path.stem
            resuming = out_path.exists()
            if resuming:
                saved = load_json(out_path)
                if (
                    saved.get("judge_protocol") != ANALYTICAL_PROTOCOL
                    or saved.get("judge_model") != args.judge_model
                ):
                    raise ValueError(
                        f"Archived score uses a different judge protocol or model: {out_path}. "
                        "Use a new run ID."
                    )
                if not (
                    saved.get("reason") == "judge_error"
                    and saved.get("verdict") == saved.get("analytical_verdict") == "excluded"
                ):
                    continue

            ref_path = question_path(ref_dir, qid)
            if not ref_path.exists():
                ref_path = ref_path.with_suffix(".json.gz")
            reference = load_json(ref_path)
            if reference.get("sql") != question["expected_sql"]:
                raise ValueError(f"Reference SQL does not match the selected question: q{qid}")
            candidate = load_json(question_path(source, qid))
            if resuming:
                _archive_judge_error(out_path, request_dir)
                console.print(f"Retrying {system} q{qid} after judge_error")
            judge = partial(
                _call_judge_with_retry,
                model=args.judge_model,
                folder=request_dir,
            )
            task = asyncio.create_task(
                _score_one_async(
                    sem,
                    question=question,
                    schema_text=schema_text,
                    reference=reference,
                    candidate=candidate,
                    judge=judge,
                )
            )
            tasks.append((system, qid, out_path, task))

    with Progress() as progress:
        prog = progress.add_task("scoring", total=len(tasks))
        for system, qid, out_path, task in tasks:
            result = await task
            record = {
                "question_id": qid,
                "system": system,
                **asdict(result),
                "judge_model": args.judge_model,
                "judge_protocol": ANALYTICAL_PROTOCOL,
            }
            write_json(out_path, record)
            progress.advance(prog)

    console.print(f"Scoring done for run {args.run_id}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    add_runner_options(parser)
    parser.add_argument(
        "--judge-model",
        choices=JUDGE_MODELS,
        default=JUDGE_MODEL,
        help="Judge model (default: %(default)s)",
    )
    parser.add_argument("--system", action="append", help="Repeat to score selected systems.")
    args = parser.parse_args(argv)
    return asyncio.run(main_async(args))


if __name__ == "__main__":
    raise SystemExit(main())
