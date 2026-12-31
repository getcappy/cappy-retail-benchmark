import hashlib
import json
import re
from pathlib import Path

import pytest

from benchmarks.text_to_sql.config import REPO_ROOT


def test_public_testsets_and_examples_are_separate():
    fixtures = REPO_ROOT / "fixtures"
    main = json.loads((fixtures / "doris_main100.json").read_text())["questions"]
    icl = json.loads((fixtures / "doris_icl20.json").read_text())["questions"]
    assert [q["id"] for q in icl] == list(range(101, 121))
    examples = (REPO_ROOT / "contexts/cappy_question_sql_pairs/agent.md").read_text()
    assert examples.count("### Example ") == 100
    assert all(q["question"] in examples for q in main)
    assert all(q["expected_sql"] in examples for q in main)
    assert all(q["question"] not in examples for q in icl)
    cappy = (REPO_ROOT / "contexts/cappy/agent.md").read_text()
    rules = cappy.split("## Answering questions")[1].strip()
    assert rules in examples
    schema_only = (REPO_ROOT / "contexts/cappy_schema_only/agent.md").read_text()
    assert schema_only.split("## Answering questions")[1].strip() == rules
    assert examples.split("## Answering questions")[1].split("## Examples")[0].strip() == rules
    assert 'chart_type="table"' in rules
    assert "Ask for clarification only" in rules
    assert "Deliver the direct answer first" in rules
    assert len(re.findall(r"^- ", rules, re.MULTILINE)) == 5


def test_shared_tables_do_not_supply_business_defaults_or_examples():
    from benchmarks.text_to_sql.projects import PROFILES, documents

    schema = documents("cappy_schema_only")
    tables = {k: v for k, v in schema.items() if k.startswith("tables/")}
    assert set(schema) == {*tables, "agent.md"}
    assert len(tables) == 25
    for profile in PROFILES:
        files = documents(profile)
        assert {k: v for k, v in files.items() if k.startswith("tables/")} == tables
        if profile in ("cappy", "cappy_semantic"):
            assert "DEFAULT for any sales question" in files["playbooks/select-fact-table.md"]
        else:
            assert "playbooks/select-fact-table.md" not in files
    for doc in tables.values():
        assert "# Table Schema" in doc and "# Relationships" in doc
        for hint in (
            "- compare:",
            "- default time:",
            "# Sample Data",
            "default for unqualified sales",
            "use FactSales only",
        ):
            assert hint not in doc


@pytest.mark.parametrize("legacy", [True, False])
def test_new_project_pins_commit_before_verifying_read_workspace(tmp_path, monkeypatch, legacy):
    from types import SimpleNamespace
    from urllib.error import HTTPError

    from benchmarks.text_to_sql import projects

    calls = []

    class FakeCappy:
        base = "http://localhost:5005"

        def trpc(self, method, params=None, *, mutation=False):
            calls.append(method)
            if method == "project.listForCurrentUser":
                return []
            if method == "project.createBuiltin":
                return {"projectId": "test"}
            if method == "contextExplorer.commitChanges":
                return {"commit": "a" * 40}
            if method == "contextExplorer.pinReadCommit":
                assert mutation and params == {"commit": "a" * 40}
                if legacy:
                    raise HTTPError(self.base, 404, "Not Found", {}, None)

    monkeypatch.setattr(projects, "Cappy", lambda *_: FakeCappy())
    monkeypatch.setattr(projects, "project_config", lambda: "test")
    monkeypatch.setattr(projects, "documents", lambda _: {"agent.md": "test"})
    monkeypatch.setattr(projects, "load_doris_config", lambda: SimpleNamespace(password="x"))
    monkeypatch.setattr(projects, "check_project", lambda *_: calls.append("verify"))
    projects.initialize(FakeCappy.base, None, "cappy", "demo", selection_dir=tmp_path)
    assert calls[-3:] == [
        "contextExplorer.commitChanges", "contextExplorer.pinReadCommit", "verify"
    ]
    assert (tmp_path / "project-cappy.json").is_file()


def test_incomplete_or_excluded_run_cannot_publish_accuracy():
    from scripts.reproduce import validate_scores

    records = {1: {"verdict": "pass", "analytical_verdict": "pass"}}
    with pytest.raises(ValueError, match="missing"):
        validate_scores(records, [1, 2])
    records[2] = {"verdict": "excluded", "analytical_verdict": "excluded"}
    with pytest.raises(ValueError, match="excluded"):
        validate_scores(records, [1, 2])


def test_catalog_ranking_keeps_full_precision_and_basket_gold_is_unchanged():
    fixture = "fixtures/doris_main100.json"
    main = json.loads((REPO_ROOT / fixture).read_text())["questions"]
    sql = main[26]["expected_sql"]
    assert "ROUND(" not in sql.upper()
    assert "ORDER BY margin_pct DESC, ProductName, ProductKey LIMIT 10" in sql
    # Both earlier snapshots used this same deduplicated order-pair query.
    expected = "0d20fa0fb2c889c533ab081166e669e91ff9a74a30c54221cc72dea916de35e4"
    assert hashlib.sha256(main[32]["expected_sql"].encode()).hexdigest() == expected


def test_quota_rankings_use_unrounded_rates_and_purchase_spans_include_zero():
    main = json.loads((REPO_ROOT / "fixtures/doris_main100.json").read_text())["questions"]
    sql = {q["id"]: q["expected_sql"].upper() for q in main}
    for qid in (79, 85):
        assert "ROUND(" not in sql[qid]
        assert "SCENARIOKEY = 2" in sql[qid]
        assert "ORDER BY ATTAINMENT_PCT DESC" in sql[qid]
    assert "DATEDIFF(CUST.LAST_D, CUST.FIRST_D)" in sql[80]
    assert "CUST.FIRST_D <> CUST.LAST_D" not in sql[80]


@pytest.mark.parametrize("suite", ["main100", "icl20"])
def test_published_questions_match_captured_content(suite):
    manifest = json.loads((REPO_ROOT / "evidence/manifest.json").read_text())
    data = json.loads((REPO_ROOT / f"fixtures/doris_{suite}.json").read_text())
    rows = json.dumps(data["questions"], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    expected = {
        "main100": "9179887f04c4da9b8d7cb8e83104e0edb737e7e0afb2034849ed553da6ba12a9",
        "icl20": "d1b5b9f4f949127c47172433248691fdd48c28dc42ef871ab784fde20c879eed",
    }[suite]
    assert hashlib.sha256(rows.encode()).hexdigest() == expected
    assert manifest["fixtures"][suite]["questions_sha256"] == expected


def test_main100_review_reference_contracts():
    fixture = REPO_ROOT / "fixtures/doris_main100.json"
    main = json.loads(fixture.read_text())["questions"]
    sql = {q["id"]: q["expected_sql"].upper() for q in main}
    assert "NORTH AMERICA" in sql[25] and "NO SEASON" not in sql[25]
    assert "ONHANDQUANTITY * UNITCOST" in sql[34] and "P.UNITCOST" not in sql[34]
    assert "MAX(SALESAMOUNT)" in sql[58] and "ROUND(" not in sql[58]
    assert "SELECT DISTINCT STOREMANAGER" in sql[65]
    assert "GROUP BY S.STOREMANAGER, S.STOREKEY" in sql[65]
    assert "HAVING SUM(F.SALESAMOUNT) > 5000000" in sql[65]
    assert "LIMIT" not in sql[65] and "LIMIT" not in sql[67]
    assert "SUM(F.SALESAMOUNT)" in sql[74] and "ORDER BY SALES DESC, PRODUCTKEY" in sql[74]
    assert "RETENTION_2008_PCT" in sql[83] and "RETENTION_2009_PCT" in sql[83]
    assert "STORE_KEY IS NULL" not in sql[85] and "AS STORE_KEY" in sql[85]
    assert "PROMO_TO_FULLPRICE_RATIO" in sql[95] and "TOTAL_DISCOUNT_GIVEN" in sql[95]


def test_token_auth_works_without_a_local_auth_file(tmp_path, monkeypatch):
    from benchmarks.text_to_sql.runners.cappy import Cappy

    monkeypatch.setenv("CAPPY_TOKEN", "test-token")
    app = Cappy("http://localhost:5005", "project", tmp_path / "missing.json")
    assert app.headers["Authorization"] == "Bearer test-token"


def test_failed_reference_can_resume_without_replacing_successes(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from mysql.connector import DatabaseError

    from benchmarks.text_to_sql import paths
    from scripts import run_reference

    monkeypatch.setattr(paths, "REPO_ROOT", tmp_path)
    executed = []

    def execute(sql):
        executed.append(sql)
        if len(executed) == 2:
            raise DatabaseError("MEM_LIMIT_EXCEEDED")
        return SimpleNamespace(rows=[[1]], columns=["n"], exec_ms=10)

    monkeypatch.setattr(
        run_reference, "make_doris_client", lambda: SimpleNamespace(execute=execute)
    )
    args = ["--run-id", "retry", "--ids", "1,2"]
    assert run_reference.main(args) == 1
    assert run_reference.main(args) == 0
    assert len(executed) == 3
    assert executed[1] == executed[2]


def test_question_sql_pairs_are_blocked_on_main100_before_a_model_call():
    from types import SimpleNamespace

    from scripts.reproduce import execute

    with pytest.raises(ValueError, match="cappy_question_sql_pairs"):
        execute(SimpleNamespace(suite="main100", context="cappy_question_sql_pairs", ids=None))


@pytest.mark.parametrize("context", ["cappy_schema_only", "cappy"])
@pytest.mark.parametrize("judge", ["k3.2-flash", "k3.1-pro", "deepseek-flash"])
def test_cappy_judge_selection_is_independent_of_answer_model(
    tmp_path, monkeypatch, judge, context
):
    from scripts import reproduce

    monkeypatch.setenv("KIMI_API_KEY", "test-key")
    if judge != "deepseek-flash":
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    else:
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setattr(reproduce, "load_dotenv", lambda *_: None)
    monkeypatch.setattr(reproduce, "run_dir", lambda _: tmp_path / "run")
    monkeypatch.setattr(reproduce, "Cappy", lambda *_: None)
    monkeypatch.setattr(reproduce, "check_project", lambda *_: None)
    calls = {}

    def call(cmd, **kwargs):
        name = Path(cmd[1]).name
        calls[name] = cmd
        if name == "run_reference.py":
            reproduce.write_json(
                tmp_path / "run/reference/q01.json",
                {
                    "capture": "complete",
                    "rows": [[1]],
                    "row_count": 1,
                },
            )
        elif name == "score_run.py":
            reproduce.write_json(
                tmp_path / "run/scoring/cappy/q01.json",
                {
                    "question_id": 1,
                    "verdict": "pass",
                    "analytical_verdict": "pass",
                },
            )

    monkeypatch.setattr(reproduce.subprocess, "run", call)
    argv = ["reproduce.py", "run", "main100", context, "--project", "test", "--ids", "1"]
    if context == "cappy_schema_only":
        argv.extend(["--workers", "2"])
    if judge != "k3.2-flash":
        argv.extend(["--judge-model", judge])
    monkeypatch.setattr(reproduce.sys, "argv", argv)
    reproduce.main()
    assert calls["run_cappy.py"][-2:] == ["--model", "deepseek-flash"]
    assert calls["score_run.py"][-2:] == ["--judge-model", judge]
    for script in ("run_cappy.py", "score_run.py"):
        cmd = calls[script]
        assert cmd[cmd.index("--workers") + 1] == ("2" if context == "cappy_schema_only" else "1")
    assert reproduce.load_json(tmp_path / "run/summary.json")["judge_model"] == judge


def test_rejudge_only_scores_copies_and_preserves_source(tmp_path, monkeypatch):
    from benchmarks.text_to_sql import paths, scorer
    from scripts import reproduce, score_run

    monkeypatch.setattr(paths, "REPO_ROOT", tmp_path)
    monkeypatch.setenv("KIMI_API_KEY", "test-key")
    monkeypatch.setattr(reproduce, "load_dotenv", lambda *_: None)
    source = tmp_path / "snapshot" / "example"
    benchmark = reproduce.benchmark_for("main100")
    question = reproduce.load_json(benchmark)["questions"][0]
    reproduce.write_json(source / "experiment.json", {
        "suite": "main100", "system": "cappy", "context": "cappy", "question_ids": [1],
        "benchmark_sha256": reproduce.digest(benchmark),
        "schema_sha256": reproduce.digest(reproduce.SCHEMA),
        "judge_model": "k3.1-pro",
    })
    table = {"sql": question["expected_sql"], "columns": ["n"], "rows": [[42]],
             "row_count": 1, "capture": "complete"}
    reproduce.write_json(source / "reference/q01.json", table)
    answer = source / "cappy/q01.json"
    reproduce.write_json(answer, {"delivery": scorer.query_candidate(table)})
    original = source / "scoring/cappy/q01.json"
    reproduce.write_json(original, {"verdict": "fail"})
    calls = []

    def invoke(url, key, body):
        calls.append(json.loads(body)["model"])
        result = {"strict_verdict": "pass", "analytical_verdict": "pass", "reason": "OK"}
        return json.dumps({
            "model": "k3.2-flash", "status": "completed",
            "output": [{"type": "message", "content": [
                {"type": "output_text", "text": json.dumps(result)}
            ]}],
        }).encode()

    def call(script, *options):
        assert script == "score_run.py"
        assert score_run.main(list(options)) == 0

    monkeypatch.setattr(scorer, "_invoke_api_judge", invoke)
    monkeypatch.setattr(reproduce, "call", call)
    monkeypatch.setattr(reproduce.sys, "argv", [
        "reproduce.py", "rejudge", str(source), "--run-id", "fresh",
    ])
    reproduce.main()
    reproduce.main()
    assert calls == ["k3.2-flash"]
    assert reproduce.load_json(original) == {"verdict": "fail"}
    summary = reproduce.load_json(tmp_path / "runs/fresh/summary.json")
    assert summary["analytical"] == 1 and summary["judge_model"] == "k3.2-flash"
    reproduce.write_json(answer, {"error": "changed input"})
    with pytest.raises(ValueError, match="different inputs"):
        reproduce.main()


def test_published_results_are_replayable_without_credentials(monkeypatch, capsys):
    from scripts.reproduce import replay

    for name in ("DEEPSEEK_API_KEY", "CAPPY_TOKEN", "DORIS_PASSWORD"):
        monkeypatch.delenv(name, raising=False)
    replay()
    report = capsys.readouterr().out
    assert report.count("Strict") == 5
    assert "pooled" not in report and "73/80" not in report
    assert "Analytical 92/100" in report


def test_replay_can_select_experiments(capsys):
    from scripts.reproduce import replay

    replay(["ICL-Pairs"])
    report = capsys.readouterr().out
    assert report.count("Strict") == 1 and "ICL-Pairs" in report
    with pytest.raises(ValueError, match="Unknown experiment"):
        replay(["ICL-Pairs", "unknown"])


def test_historical_spelling_still_works(monkeypatch):
    from scripts import reproduce

    profiles = []
    monkeypatch.setattr(reproduce, "execute", lambda args: profiles.append(args.context))
    monkeypatch.setattr(reproduce, "load_dotenv", lambda *_: None)
    for name in ("cappy_sematic", "cappy_semantic"):
        monkeypatch.setattr(reproduce.sys, "argv", ["reproduce.py", "run", "icl20", name])
        reproduce.main()
        assert reproduce.documents(name) == reproduce.documents("cappy")
    assert profiles == ["cappy_semantic", "cappy_semantic"]


def test_replay_preserves_each_condition(capsys):
    from scripts.reproduce import replay

    expected = {
        "Main-Schema": (54, 70, 100),
        "Main-Semantics": (67, 92, 100),
        "ICL-Schema": (14, 14, 20),
        "ICL-Semantics": (17, 20, 20),
        "ICL-Pairs": (20, 20, 20),
    }
    replay(list(expected))
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == len(expected)
    for experiment, (strict, analytical, size) in expected.items():
        (line,) = [line for line in lines if f" {experiment} " in line]
        assert f"Strict {strict}/{size}" in line
        assert f"Analytical {analytical}/{size}" in line


def test_icl_context_isolated_from_evaluation_questions():
    from benchmarks.text_to_sql.projects import ICL_PROFILES, check_separation, documents

    for profile in ICL_PROFILES:
        docs = documents(profile)
        check_separation(docs, REPO_ROOT / "fixtures/doris_icl20.json")
    with pytest.raises(ValueError, match="reference SQL"):
        check_separation(
            documents("cappy_question_sql_pairs"), REPO_ROOT / "fixtures/doris_main100.json"
        )


def test_icl_batch_and_replay_use_the_same_profile_order(monkeypatch, capsys):
    from scripts import reproduce

    expected = ["cappy_schema_only", "cappy_semantic", "cappy_question_sql_pairs"]
    calls = []
    monkeypatch.setattr(reproduce, "execute", lambda args: calls.append(args.context))
    monkeypatch.setattr(reproduce, "load_dotenv", lambda *_: None)
    monkeypatch.setattr(reproduce.sys, "argv", ["reproduce.py", "run", "icl20", "all"])
    reproduce.main()
    assert calls == expected
    reproduce.replay()
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].split()[:2] == ["main100", "Main-Schema"]
    icl = [line.split()[1] for line in lines if line.startswith("icl20")]
    assert icl == ["ICL-Schema", "ICL-Semantics", "ICL-Pairs"]
    assert reproduce.documents("cappy") == reproduce.documents("cappy_semantic")
