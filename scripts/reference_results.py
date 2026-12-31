"""Recount the five published Cappy conditions using the standard library."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = set(range(1, 101))
ICL = set(range(101, 121))
GROUPS = {
    "main-schema": ("main100", "cappy-raw"),
    "main-semantic": ("main100", "cappy-sem"),
    "icl-schema": ("icl20", "icl-schema"),
    "icl-semantic": ("icl20", "icl-semantic"),
    "icl-pairs": ("icl20", "icl-pairs"),
}
SUITES = {"main100": MAIN, "icl20": ICL}


def unchanged_ids():
    def questions(path):
        records = json.loads((ROOT / path).read_text(encoding="utf-8"))["questions"]
        if [q["id"] for q in records] != sorted(MAIN):
            raise ValueError("Unexpected Main100 IDs")
        return {q["id"]: q for q in records}

    original = questions("fixtures/text_to_sql_benchmark.json")
    revised = questions("fixtures/doris_main100.json")
    rows = json.loads((ROOT / "fixtures/question_changes.json").read_text(encoding="utf-8"))
    changed = set()
    for row in rows:
        q = row["id"]
        if q not in MAIN or q in changed or row["changes"] not in (
            ["question"], ["gold"], ["question", "gold"]
        ):
            raise ValueError(f"Invalid revision for q{q}")
        changed.add(q)
    if {r["id"] for r in rows if "question" in r["changes"]} != {
        q for q in MAIN if original[q]["question"] != revised[q]["question"]
    }:
        raise ValueError("Question revisions do not match the fixtures")
    return MAIN - changed


def verdict_pair(row):
    pair = row["verdict"], row["analytical_verdict"]
    if pair not in {("pass", "pass"), ("fail", "pass"), ("fail", "fail")}:
        raise ValueError(f"Invalid Strict and Analytical verdicts: {pair}")
    return pair


def read_groups():
    groups = {name: {} for name in GROUPS}
    for suite, ids in SUITES.items():
        folder = ROOT / "evidence" / suite
        if {f.name for f in folder.glob("q*.json")} != {f"q{qid:02}.json" for qid in ids}:
            raise ValueError(f"Unexpected question files for {suite}")
        arms = {arm: name for name, (key, arm) in GROUPS.items() if key == suite}
        for qid in sorted(ids):
            path = folder / f"q{qid:02}.json"
            entry = json.loads(path.read_text(encoding="utf-8"))
            if entry["question_id"] != qid or entry["arms"].keys() != arms.keys():
                raise ValueError(f"Unexpected question or conditions in {path}")
            for arm, row in entry["arms"].items():
                groups[arms[arm]][qid] = verdict_pair(row)
    return groups


def main():
    for group, records in read_groups().items():
        strict = sum(pair[0] == "pass" for pair in records.values())
        analytical = sum(pair[1] == "pass" for pair in records.values())
        size = len(records)
        print(f"{group:16} Strict {strict}/{size}  Analytical {analytical}/{size}")


if __name__ == "__main__":
    main()
