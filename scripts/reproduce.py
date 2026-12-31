"""Replay published verdicts or run a fresh Doris experiment."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from copy import copy
from datetime import UTC, datetime
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchmarks.text_to_sql.config import REPO_ROOT
from benchmarks.text_to_sql.paths import question_path, run_dir
from benchmarks.text_to_sql.projects import (
    ICL_PROFILES,
    PROFILES,
    canonical_profile,
    check_project,
    check_separation,
    documents,
    initialize,
)
from benchmarks.text_to_sql.runners.cappy import Cappy
from benchmarks.text_to_sql.runners.deepseek import ASTRA, MODEL, PROVIDERS, system_name
from benchmarks.text_to_sql.scorer import (
    ANALYTICAL_PROTOCOL,
    JUDGE_MODEL,
    JUDGE_SYSTEM_PROMPT,
    KIMI_JUDGE_MODELS,
)
from benchmarks.text_to_sql.testset import digest, load_json, write_json
from scripts import public_evidence
from scripts.setup_doris import LOCAL_ENV, setup, verify

FIXTURES = REPO_ROOT / "fixtures"
SCHEMA = FIXTURES / "retail_schema_doris.sql"
SUITES = {"main100": range(1, 101), "icl20": range(101, 121)}
MD = FIXTURES / "semantic_layer_doris.md"
SQL_ARMS = {
    "deepseek": (MODEL, True),  # Original CLI alias
    "ds-raw": (MODEL, False),
    "ds-sem": (MODEL, True),
    "astra-raw": (ASTRA, False),
    "astra-sem": (ASTRA, True),
}


def benchmark_for(suite):
    path = FIXTURES / f"doris_{suite}.json"
    if [q["id"] for q in load_json(path)["questions"]] != list(SUITES[suite]):
        raise ValueError(f"Unexpected question IDs for {suite}")
    return path


def validate_scores(records, ids):
    if set(records) != set(ids):
        raise ValueError(f"Score IDs missing or unexpected: {sorted(set(records) ^ set(ids))}")
    for qid, record in records.items():
        for field in ("verdict", "analytical_verdict"):
            if record.get(field) not in ("pass", "fail"):
                reason = record.get("reason")
                raise ValueError(f"q{qid} has an excluded or missing {field}: {reason}")


def summarize(data, ids):
    records = {s["question_id"]: s for s in data["scores"]}
    if len(records) != len(data["scores"]):
        raise ValueError("Duplicate question in score archive")
    validate_scores(records, ids)
    summary = {"suite": data["suite"], "context": data["context"], "questions": len(ids)}
    for metric, key in (("strict", "verdict"), ("analytical", "analytical_verdict")):
        passed = sum(record[key] == "pass" for record in records.values())
        summary[metric] = passed
        summary[f"{metric}_fails"] = sorted(q for q, v in records.items() if v[key] == "fail")
    label = data.get("experiment", canonical_profile(data["context"]))
    print(
        f"{data['suite']:<9} {label:<41} "
        f"Strict {summary['strict']}/{len(ids)}   Analytical {summary['analytical']}/{len(ids)}",
        flush=True,
    )
    return summary


def replay(experiments=None):
    order = ("Main-Schema", "Main-Semantics", "ICL-Schema", "ICL-Semantics", "ICL-Pairs")
    selected = set(experiments or order)
    if selected - set(order):
        raise ValueError(f"Unknown experiment: {sorted(selected - set(order))}")
    public_evidence.check_files()
    results = public_evidence.experiments()
    if set(results) != set(order):
        raise ValueError("Expected exactly five controlled Cappy experiments")
    for experiment in order:
        if experiment in selected:
            data = results[experiment]
            suite, arm = data["suite"], data["arm"]
            scores = [
                {"question_id": qid, **public_evidence.record(suite, qid)["arms"][arm]}
                for qid in SUITES[suite]
            ]
            summarize({**data, "scores": scores}, SUITES[suite])


def selection(args):
    if args.context in SQL_ARMS:
        return {}
    if args.project:
        return {"project": args.project, "url": args.url}
    saved = REPO_ROOT / "runs" / f"project-{args.context}.json"
    if not saved.exists() and args.context == "cappy_semantic":
        saved = saved.with_name("project-cappy_sematic.json")
    if not saved.exists():
        raise ValueError(f"Run init {args.context} first or supply --project and --url")
    return load_json(saved)


def call(script, *options):
    subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / script), *options],
        cwd=REPO_ROOT,
        check=True,
    )


def rejudge(args):
    source = args.source.resolve()
    original = load_json(source / "experiment.json")
    system = original["system"]
    ids = original["question_ids"]
    suite = original["suite"]
    if system not in ("cappy", system_name(MODEL), system_name(ASTRA)) or suite not in SUITES:
        raise ValueError("Expected a Doris reproduction run")
    if not ids or ids != sorted(set(ids)) or not set(ids).issubset(SUITES[suite]):
        raise ValueError("Invalid source question IDs")
    benchmark = benchmark_for(suite)
    current_hash = digest(benchmark)
    if original["benchmark_sha256"] != current_hash or original["schema_sha256"] != digest(SCHEMA):
        raise ValueError("Use the source run's benchmark and schema for rejudging")
    if not re.fullmatch(r"[\w-]+", args.run_id):
        raise ValueError("Invalid run ID")
    root = run_dir(args.run_id)
    if root.resolve() == source:
        raise ValueError("Choose a new run ID for rejudging")
    files = [question_path(Path(folder), i) for folder in ("reference", system) for i in ids]
    hashes = {str(f): digest(source / f) for f in files}
    cfg = {
        **original,
        "rescored_from": source.name,
        "input_sha256": hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "judge_model": args.judge_model,
        "judge_protocol": ANALYTICAL_PROTOCOL,
        "judge_prompt_sha256": hashlib.sha256(JUDGE_SYSTEM_PROMPT.encode()).hexdigest(),
    }
    manifest = root / "experiment.json"
    if root.exists():
        if not manifest.is_file() or load_json(manifest) != cfg:
            raise ValueError("Run ID already used with different inputs or judge")
    else:
        root.mkdir(mode=0o700, parents=True)
        write_json(manifest, cfg)
    for f in files:
        target = root / f
        if not target.exists():
            target.parent.mkdir(exist_ok=True)
            tmp = target.with_suffix(".partial")
            shutil.copyfile(source / f, tmp)
            tmp.replace(target)
        if digest(target) != hashes[str(f)]:
            raise ValueError(f"Run input changed: {target}")
    print(f"Run ID: {args.run_id}", flush=True)
    score_and_report(args.run_id, cfg, benchmark)


def execute(args):
    benchmark = benchmark_for(args.suite)
    ids = list(SUITES[args.suite])
    if args.ids:
        selected = {int(value) for value in args.ids.split(",")}
        if not selected.issubset(ids):
            raise ValueError(f"Question IDs outside {args.suite}")
        ids = sorted(selected)
    context = args.context
    allowed = ("cappy", "cappy_schema_only") if args.suite == "main100" else ICL_PROFILES
    if context not in SQL_ARMS and context not in allowed:
        raise ValueError(f"Invalid profile {context} for {args.suite}. Choose from {allowed}.")
    if args.judge_model in KIMI_JUDGE_MODELS and not os.environ.get("KIMI_API_KEY"):
        raise ValueError("Set KIMI_API_KEY for Kimi scoring")
    if args.judge_model == "deepseek-flash" and not os.environ.get(
        "DEEPSEEK_API_KEY"
    ):
        raise ValueError("Set DEEPSEEK_API_KEY for Flash generation or scoring")
    project = selection(args)
    if context in SQL_ARMS:
        model, semantic = SQL_ARMS[context]
        key_name = PROVIDERS[model][2]
        if not os.environ.get(key_name):
            raise ValueError(f"Set {key_name} for {model}")
        system = system_name(model)
        context_hash = digest(MD if semantic else SCHEMA)
    else:
        system = "cappy"
        docs = documents(context)
        check_separation(docs, benchmark)
        api = Cappy(project["url"], project["project"], args.auth_file)
        check_project(api, docs)
        context_hash = hashlib.sha256(json.dumps(docs, sort_keys=True).encode()).hexdigest()
    run_id = args.run_id or datetime.now(UTC).strftime(f"{args.suite}-{context}-%Y%m%d-%H%M%S-%f")
    if not re.fullmatch(r"[\w-]+", run_id):
        raise ValueError("Invalid run ID")
    root = run_dir(run_id)
    manifest = root / "experiment.json"
    cfg = {
        "suite": args.suite,
        "context": context,
        "system": system,
        "question_ids": ids,
        "benchmark_sha256": digest(benchmark),
        "schema_sha256": digest(SCHEMA),
        "context_sha256": context_hash,
        "judge_model": args.judge_model,
        "judge_protocol": ANALYTICAL_PROTOCOL,
        "judge_prompt_sha256": hashlib.sha256(JUDGE_SYSTEM_PROMPT.encode()).hexdigest(),
        **project,
    }
    if root.exists():
        if not manifest.exists() or load_json(manifest) != cfg:
            raise ValueError("This run has different inputs. Use a fresh run ID.")
    else:
        root.mkdir(mode=0o700, parents=True)
        write_json(manifest, cfg)
    print(f"Run ID: {run_id}", flush=True)
    common = ["--run-id", run_id, "--benchmark", str(benchmark)]
    selected = ["--ids", ",".join(map(str, ids))]
    workers = getattr(args, "workers", 1)
    collect = [*common, *selected, "--workers", str(workers), "--schema", str(SCHEMA)]

    call("run_reference.py", *common, *selected, "--database", "doris")
    for qid in ids:
        ref = load_json(question_path(root / "reference", qid))
        if (
            ref.get("capture") != "complete"
            or ref.get("error")
            or len(ref["rows"]) != ref["row_count"]
        ):
            raise ValueError(
                f"Reference output incomplete for q{qid}. Resolve the database error and resume."
            )
    if system == "cappy":
        call(
            "run_cappy.py",
            *collect,
            "--project",
            project["project"],
            "--url",
            project["url"],
            "--auth-file",
            str(args.auth_file),
            "--model",
            "deepseek-flash",
        )
        check_project(api, docs)
    else:
        if semantic:
            collect.extend(["--semantic", str(MD)])
        call("run_deepseek.py", *collect, "--database", "doris", "--model", model)
    score_and_report(run_id, cfg, benchmark, workers=workers)


def score_and_report(run_id, cfg, benchmark, *, workers=1):
    root = run_dir(run_id)
    ids, system = cfg["question_ids"], cfg["system"]
    common = ["--run-id", run_id, "--benchmark", str(benchmark)]
    call(
        "score_run.py",
        *common,
        "--ids",
        ",".join(map(str, ids)),
        "--workers",
        str(workers),
        "--schema",
        str(SCHEMA),
        "--system",
        system,
        "--judge-model",
        cfg["judge_model"],
    )
    scores = [load_json(question_path(root / "scoring" / system, qid)) for qid in ids]
    judge_errors = [
        s["question_id"] for s in scores
        if s.get("reason") == "judge_error"
        and s.get("verdict") == s.get("analytical_verdict") == "excluded"
    ]
    if judge_errors:
        raise SystemExit(
            f"Judge requests failed for {judge_errors}. Retry the same command with "
            f"--run-id {run_id} to resume. Completed verdicts will be reused."
        )
    summary = summarize({**cfg, "scores": scores}, ids)
    write_json(root / "summary.json", {**cfg, **summary, "run_id": run_id})
    if ids == list(SUITES[cfg["suite"]]):
        call("report_run.py", *common)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    playback = commands.add_parser("replay", help="Recalculate published scores offline")
    playback.add_argument("--experiment", nargs="+", help="e.g. Main-Schema Main-Semantics")
    commands.add_parser("audit", help="Verify evidence, verdicts and contexts offline")
    inspect = commands.add_parser("inspect", help="Read a published answer offline")
    inspect.add_argument("suite", choices=SUITES)
    inspect.add_argument("--id", required=True, type=int)
    inspect.add_argument("--arm")
    commands.add_parser("setup", help="Install the local Docker dataset")
    commands.add_parser("verify", help="Check the configured Doris database")
    init = commands.add_parser("init", help="Create a new isolated Cappy project")
    init.add_argument("context", type=canonical_profile, choices=PROFILES)
    init.add_argument("--name")
    run = commands.add_parser("run", help="Run an experiment")
    run.add_argument(
        "--workers", type=int, default=1, help="Parallel answers and judge calls per phase"
    )
    run.add_argument("suite", choices=SUITES)
    run.add_argument("context", type=canonical_profile, choices=(*PROFILES, *SQL_ARMS, "all"))
    run.add_argument("--project", help="Existing Cappy project with the selected context")
    run.add_argument("--ids")
    run.add_argument("--run-id")
    rescore = commands.add_parser(
        "rejudge", help="Score saved reference results and answers in a new run"
    )
    rescore.add_argument("source", type=Path, help="Source run directory with experiment.json")
    rescore.add_argument("--run-id", required=True, help="Separate output run ID, reused on resume")
    for command in (run, rescore):
        command.add_argument(
            "--judge-model",
            choices=(*KIMI_JUDGE_MODELS, "deepseek-flash"),
            default=JUDGE_MODEL,
            help="Judge model (default: %(default)s)",
        )
    auth = REPO_ROOT / "runs/cappy-auth.json"
    for command in (init, run):
        command.add_argument("--url", default="http://localhost:5005")
        command.add_argument(
            "--auth-file", type=Path,
            default=auth if auth.exists() else Path.home() / ".cappy/auth.json",
        )
    args = parser.parse_args()
    if args.command == "run" and args.workers < 1:
        parser.error("--workers must be positive")
    if args.command == "audit":
        public_evidence.audit()
        return
    if args.command == "inspect":
        public_evidence.inspect_question(args)
        return
    if args.command == "replay":
        replay(args.experiment)
        return
    if args.command == "setup":
        setup()
        return
    load_dotenv(LOCAL_ENV)
    load_dotenv(REPO_ROOT / ".env")
    if args.command == "verify":
        verify()
    elif args.command == "rejudge":
        rejudge(args)
    elif args.command == "init":
        initialize(args.url, args.auth_file, args.context, args.name or f"contoso-{args.context}")
    elif args.context == "all":
        if args.suite != "icl20" or args.project or args.run_id:
            parser.error("Use 'run icl20 all' with initialized projects and automatic run IDs.")
        for profile in ICL_PROFILES:
            arm = copy(args)
            arm.context = profile
            execute(arm)
    else:
        execute(args)


if __name__ == "__main__":
    main()
