"""Inspect published answers and audit the release offline."""

import hashlib
import json
from pathlib import Path

from benchmarks.text_to_sql.projects import documents
from benchmarks.text_to_sql.scorer import JUDGE_SYSTEM_PROMPT
from benchmarks.text_to_sql.testset import digest, load_json
from scripts.reference_results import GROUPS, SUITES, unchanged_ids, verdict_pair

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evidence"
SCHEMA = ROOT / "fixtures/retail_schema_doris.sql"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def check_context(archive):
    docs = documents(archive["context"])
    if sha(json.dumps(docs, sort_keys=True)) != archive["context_sha256"]:
        raise ValueError(f"Context changed since {archive['experiment']}")
    if sha(JUDGE_SYSTEM_PROMPT) != archive["judge_prompt_sha256"]:
        raise ValueError(f"Judge changed since {archive['experiment']}")


def record(suite, qid):
    if qid not in SUITES.get(suite, set()):
        raise ValueError(f"Unknown {suite} question {qid}")
    row = load_json(DATA / suite / f"q{qid:02}.json")
    if row["question_id"] != qid:
        raise ValueError(f"Evidence ID mismatch for q{qid}")
    return row


def check_inputs(data, manifest):
    suite = data["suite"]
    fixture = ROOT / "fixtures" / f"doris_{suite}.json"
    provenance = manifest["fixtures"][suite]
    questions = json.dumps(
        load_json(fixture)["questions"], sort_keys=True, ensure_ascii=False, separators=(",", ":")
    )
    if (
        data["benchmark_sha256"] != provenance["public_sha256"]
        or digest(fixture) != provenance["public_sha256"]
        or sha(questions) != provenance["questions_sha256"]
        or data["schema_sha256"] != digest(SCHEMA)
        or data["data_manifest_sha256"] != digest(ROOT / "fixtures/doris_data.json")
    ):
        raise ValueError(f"Fixture hash mismatch: {suite}")
    check_context(data)


def experiments():
    manifest = load_json(DATA / "manifest.json")
    results = {}
    for data in manifest["experiments"]:
        label = data["experiment"]
        if label in results or data["study"] != "controlled-context":
            raise ValueError(f"Unexpected or duplicate experiment: {label}")
        check_inputs(data, manifest)
        results[label] = data
    return results


def check_files():
    checksums = load_json(DATA / "checksums.json")
    for suite, ids in SUITES.items():
        for qid in ids:
            if f"evidence/{suite}/q{qid:02}.json" not in checksums:
                raise ValueError(f"Missing checksum for {suite} q{qid}")
    for path, expected in checksums.items():
        if digest(ROOT / path) != expected:
            raise ValueError(f"Release checksum mismatch: {path}")


def audit():
    check_files()
    unchanged_ids()
    configs = experiments()
    if len(configs) != len(GROUPS) or {(d["suite"], d["arm"]) for d in configs.values()} != set(
        GROUPS.values()
    ):
        raise ValueError("Expected exactly five Cappy conditions")
    expected_files = set()
    count = 0
    for suite in SUITES:
        arms = {arm for name, arm in GROUPS.values() if name == suite}
        for item in load_json(ROOT / f"fixtures/doris_{suite}.json")["questions"]:
            qid = item["id"]
            expected_files.add(DATA / suite / f"q{qid:02}.json")
            entry = record(suite, qid)
            if entry["reference"]["sql"] != item["expected_sql"]:
                raise ValueError(f"Reference mismatch for {suite} q{qid}")
            if entry["arms"].keys() != arms:
                raise ValueError(f"Unexpected arms for {suite} q{qid}")
            for arm, row in entry["arms"].items():
                if set(row) != {
                    "verdict", "analytical_verdict", "reason", "skipped_judge", "outputs", "results"
                }:
                    raise ValueError(f"Unexpected fields for {arm} q{qid}")
                verdict_pair(row)
                if not row["outputs"] or row["skipped_judge"] or not row["reason"]:
                    raise ValueError(f"Incomplete record for {arm} q{qid}")
                count += 1
    if set(DATA.glob("**/q*.json")) != expected_files or count != 260:
        raise ValueError("Unexpected published records")
    print(f"Verified {count} Cappy answers across {len(configs)} conditions.")


def inspect_question(args):
    entry = record(args.suite, args.id)
    arms = entry["arms"]
    if args.arm and args.arm not in arms:
        raise ValueError(f"Choose an arm from {list(arms)}")
    if args.arm:
        entry["arms"] = {args.arm: arms[args.arm]}
    print(json.dumps(entry, ensure_ascii=False, indent=2))
