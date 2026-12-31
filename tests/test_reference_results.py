import json
import re

import pytest

from scripts import reference_results, reproduce


def test_revision_index_matches_documented_changes():
    root = reference_results.ROOT
    rows = json.loads((root / "fixtures/question_changes.json").read_text(encoding="utf-8"))
    ledger = (root / "QUESTION_CHANGES.md").read_text(encoding="utf-8")
    entries = re.findall(r"^\| \[q(\d+)\]\(#q\d+\) \| ([^|]+) \|", ledger, re.MULTILINE)
    labels = {"题面": ["question"], "答案": ["gold"], "题面、答案": ["question", "gold"]}
    assert len(entries) == 35
    assert rows == [{"id": int(qid), "changes": labels[label]} for qid, label in entries]


def test_reference_tables(capsys):
    reference_results.main()
    text = capsys.readouterr().out
    assert text.splitlines() == [
        "main-schema      Strict 54/100  Analytical 70/100",
        "main-semantic    Strict 67/100  Analytical 92/100",
        "icl-schema       Strict 14/20  Analytical 14/20",
        "icl-semantic     Strict 17/20  Analytical 20/20",
        "icl-pairs        Strict 20/20  Analytical 20/20",
    ]


@pytest.mark.parametrize("filename", ["REPORT.md", "REPORT_CN.md"])
def test_report_counts_match_evidence(filename):
    report = (reference_results.ROOT / filename).read_text(encoding="utf-8")
    counts = re.findall(r"^\| (Main100|ICL20) \| [^|]+ \| (\d+/\d+) \| (\d+/\d+) \|", report, re.M)
    expected = []
    for group, rows in reference_results.read_groups().items():
        suite = reference_results.GROUPS[group][0]
        strict = sum(pair[0] == "pass" for pair in rows.values())
        analytical = sum(pair[1] == "pass" for pair in rows.values())
        expected.append((suite, f"{strict}/{len(rows)}", f"{analytical}/{len(rows)}"))
    assert [(suite.lower(), strict, analytical) for suite, strict, analytical in counts] == expected


@pytest.mark.parametrize("problem", ["missing", "wrong_id", "bad_verdict", "missing_arm"])
def test_recount_requires_complete_question_records(tmp_path, monkeypatch, problem):
    entry = json.loads((reference_results.ROOT / "evidence/main100/q01.json").read_text())
    folder = tmp_path / "evidence/main100"
    folder.mkdir(parents=True)
    monkeypatch.setattr(reference_results, "ROOT", tmp_path)
    monkeypatch.setattr(reference_results, "SUITES", {"main100": {1}})
    if problem == "wrong_id":
        entry["question_id"] = 2
    elif problem == "bad_verdict":
        entry["arms"]["cappy-sem"]["verdict"] = "excluded"
    elif problem == "missing_arm":
        del entry["arms"]["cappy-sem"]
    if problem != "missing":
        (folder / "q01.json").write_text(json.dumps(entry))
    with pytest.raises(ValueError):
        reference_results.read_groups()


@pytest.mark.parametrize("arm", ["ds-raw", "ds-sem", "astra-raw", "astra-sem", "deepseek"])
def test_sql_arms(tmp_path, monkeypatch, arm):
    root = tmp_path / "run"
    monkeypatch.setattr(reproduce, "run_dir", lambda _: root)
    monkeypatch.setattr(reproduce, "load_dotenv", lambda *_: None)
    monkeypatch.setenv("KIMI_API_KEY", "test-key")
    astra = arm.startswith("astra")
    monkeypatch.setenv("OPENAI_API_KEY" if astra else "DEEPSEEK_API_KEY", "test-key")
    calls = {}

    def call(script, *args):
        calls[script] = args
        if script == "run_reference.py":
            reproduce.write_json(
                root / "reference/q01.json", {"capture": "complete", "rows": [[1]], "row_count": 1}
            )
        elif script == "score_run.py":
            system = args[args.index("--system") + 1]
            reproduce.write_json(
                root / "scoring" / system / "q01.json",
                {"question_id": 1, "verdict": "pass", "analytical_verdict": "pass"},
            )

    monkeypatch.setattr(reproduce, "call", call)
    argv = ["reproduce.py", "run", "main100", arm, "--ids", "1"]
    monkeypatch.setattr(reproduce.sys, "argv", argv)
    reproduce.main()
    args = calls["run_deepseek.py"]
    assert args[args.index("--model") + 1] == ("gpt-6.3-astra" if astra else "deepseek-flash")
    assert ("--semantic" in args) == (not arm.endswith("-raw"))
    summary = reproduce.load_json(root / "summary.json")
    assert summary["context"] == arm
    assert summary["system"] == ("codex_gpt_6_3_astra" if astra else "deepseek_flash")
