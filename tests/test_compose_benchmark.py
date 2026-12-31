import csv
import json
import os
from unittest.mock import MagicMock

import pytest

from benchmarks.text_to_sql.testset import write_json
from scripts import compose_benchmark as workflow


def test_disposable_doris_query_limits():
    from unittest.mock import call

    from scripts import setup_doris

    cursor = MagicMock()
    setup_doris.configure_batch_queries(cursor)
    assert cursor.execute.call_args_list == [
        call("SET GLOBAL parallel_pipeline_task_num = 1"),
        call("SET GLOBAL enable_spill = true"),
    ]


def test_local_connection_waits_for_disk_report(monkeypatch):
    from scripts import setup_doris

    early, ready = MagicMock(), MagicMock()
    for conn, capacity in [(early, "0.000 "), (ready, "141.375 GB")]:
        cursor = conn.cursor.return_value.__enter__.return_value
        cursor.column_names = ("Alive", "TotalCapacity")
        cursor.fetchall.return_value = [("true", capacity)]
    connect = MagicMock(side_effect=[early, ready])
    monkeypatch.setattr(setup_doris.mysql.connector, "connect", connect)
    monkeypatch.setattr(setup_doris.time, "sleep", lambda _: None)
    assert setup_doris.local_connection(9030) is ready
    early.close.assert_called_once()
    ready.close.assert_not_called()


def test_manual_setup_uses_published_ports(monkeypatch):
    from scripts import setup_doris

    def port(command, *, cwd, text):
        assert command[:-1] == ["docker", "compose", "port", "doris"]
        return "127.0.0.1:" + {"9030": "29030", "8040": "28040"}[command[-1]] + "\n"

    monkeypatch.setattr(setup_doris.subprocess, "check_output", port)
    monkeypatch.setattr(setup_doris.subprocess, "run", lambda *args, **kwargs: None)
    monkeypatch.setattr(setup_doris, "download", lambda name, source: name)
    ports = {}
    monkeypatch.setattr(setup_doris, "load_data", lambda *args, **kwargs: ports.update(kwargs))
    setup_doris.setup()
    assert ports == {"sql_port": 29030, "load_port": 28040}


@pytest.mark.parametrize(("full", "size", "groups"), [(False, 30, 2), (True, 260, 5)])
def test_compose_arms(full, size, groups):
    cases = workflow.plan(full)
    assert len(cases) == groups
    assert sum(len(ids) for _, _, ids in cases) == size
    for suite, profile, ids in cases:
        if suite == "main100":
            assert profile in ("cappy", "cappy_schema_only")
            assert set(ids) <= set(range(1, 101))
        else:
            assert ids == list(range(101, 121))


def test_default_judge_requires_both_keys_before_install(monkeypatch):
    monkeypatch.delenv("KIMI_API_KEY", raising=False)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test")
    with pytest.raises(SystemExit, match="KIMI_API_KEY"):
        workflow.run("--quick")


@pytest.mark.parametrize("judge", ["k3.2-flash", "deepseek-flash"])
def test_full_run_schedules_five_fresh_projects_without_an_archive(monkeypatch, tmp_path, judge):
    from scripts import public_evidence, reproduce, setup_doris

    def reject_audit():
        pytest.fail("A fresh run must not require archived results")

    calls = []
    monkeypatch.setenv("DEEPSEEK_API_KEY", "answer-key")
    if judge == "deepseek-flash":
        monkeypatch.delenv("KIMI_API_KEY", raising=False)
    else:
        monkeypatch.setenv("KIMI_API_KEY", "judge-key")
    monkeypatch.setattr(public_evidence, "audit", reject_audit)
    monkeypatch.setattr(workflow, "RUNS", tmp_path)
    monkeypatch.setattr(workflow, "install", lambda: None)
    monkeypatch.setattr(workflow, "start_cappy", lambda: None)
    provisioned = []
    monkeypatch.setattr(workflow, "provision", lambda key, server: provisioned.append(key))
    monkeypatch.setattr(setup_doris, "download", lambda *args, **kwargs: None)
    monkeypatch.setattr(setup_doris, "load_data", lambda *args, **kwargs: None)
    monkeypatch.setattr(reproduce, "call", lambda *args: calls.append(args))
    monkeypatch.setattr(workflow, "report", lambda results, _: calls.append(results))
    if judge == "deepseek-flash":
        workflow.run("--full", judge_model=judge)
        assert os.environ["DEEPSEEK_API_KEY"] == "answer-key"
        assert "KIMI_API_KEY" not in os.environ
    else:
        workflow.run("--full")
        assert os.environ["KIMI_API_KEY"] == "judge-key"
        assert "DEEPSEEK_API_KEY" not in os.environ
    assert provisioned == ["answer-key"]
    results = calls.pop()
    assert [call[1] for call in calls] == ["init", "run"] * 5
    assert len({call[-1] for call in calls[::2]}) == 5
    assert len(results) == 5
    for call, (suite, profile, ids, _) in zip(calls[1::2], results, strict=True):
        assert call[2:4] == (suite, profile)
        assert ids == list(range(1, 101) if suite == "main100" else range(101, 121))
        assert call[call.index("--ids") + 1] == ",".join(map(str, ids))
        assert call[call.index("--judge-model") + 1] == judge
        assert call[call.index("--workers") + 1] == "4"


@pytest.mark.parametrize("judge", ["k3.2-flash", "deepseek-flash"])
def test_report_recounts_verdicts_and_keeps_reasons(tmp_path, judge):
    run = tmp_path / "main100-cappy"
    write_json(
        run / "summary.json",
        {
            "context": "cappy",
            "question_ids": [1],
            "strict": 0,
            "analytical": 1,
            "judge_model": judge,
        },
    )
    write_json(
        run / "scoring/cappy/q01.json",
        {
            "question_id": 1,
            "verdict": "fail",
            "analytical_verdict": "pass",
            "reason": "extra, detail",
            "judge_model": judge,
        },
    )
    inputs = [("main100", "cappy", [1], 2.15)]
    workflow.report(inputs, tmp_path)
    report = (tmp_path / "report.md").read_text()
    assert "1/1 (100.0%)" in report and "0/1 (0.0%)" in report
    assert "Suite | Project" in report and "2,517" in report
    assert f"Judge: {workflow.JUDGES[judge]}" in report
    assert sorted(f.name for f in tmp_path.glob("*.md")) == ["report.md"]
    with (tmp_path / "scores.csv").open(encoding="utf-8-sig") as stream:
        row = next(csv.DictReader(stream))
        assert row["reason"] == "extra, detail" and row["judge_model"] == judge

    summary = json.loads((run / "summary.json").read_text())
    write_json(run / "summary.json", {**summary, "analytical": 0})
    with pytest.raises(ValueError, match="Score mismatch"):
        workflow.report(inputs, tmp_path)


def test_invalid_download_is_rejected(tmp_path):
    archive = tmp_path / "cappy.tar.gz"
    archive.write_bytes(b"partial")
    with pytest.raises(ValueError, match="Invalid Cappy archive"):
        workflow.verify_package(archive, "arm64")


@pytest.mark.parametrize("broken", ["FactSales", "FactOnlineSales"])
def test_verify_rejects_orphaned_sales_even_when_totals_match(monkeypatch, broken):
    from types import SimpleNamespace

    from scripts import setup_doris

    def execute(sql):
        if "LEFT ANTI JOIN" in sql:
            value = int(f"retail.{broken} " in sql)
        elif "COUNT(*)" in sql:
            value = setup_doris.CONTRACT["tables"][sql.split("`")[1]]
        elif "DISTINCT ProductKey" in sql:
            value = 2517
        elif "FactOnlineSales" in sql:
            value = 2718202629.81
        elif "FactSales" in sql:
            value = 12413657608.89
        else:
            value = 131294094
        return SimpleNamespace(rows=[[value]])

    monkeypatch.setattr(setup_doris, "make_client", lambda: SimpleNamespace(execute=execute))
    with pytest.raises(ValueError, match=broken):
        setup_doris.verify()
