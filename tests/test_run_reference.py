import json
from types import SimpleNamespace

import pytest

from benchmarks.text_to_sql import paths
from scripts import run_reference


@pytest.mark.parametrize("database", ["clickhouse", "doris"])
def test_reference_cli_records_complete_rows_for_both_databases(tmp_path, monkeypatch, database):
    monkeypatch.setattr(paths, "REPO_ROOT", tmp_path)
    benchmark = tmp_path / "benchmark.json"
    benchmark.write_text(json.dumps({"questions": [{
        "id": 801, "question": "List n", "expected_sql": "SELECT n FROM t",
    }]}))
    rows = [[n] for n in range(125)]

    class ClickHouse:
        def execute(self, sql, *, row_cap):
            assert database == "clickhouse"
            assert sql == "SELECT n FROM t"
            return SimpleNamespace(rows=rows[:row_cap], columns=["n"], exec_ms=1)

    class Doris:
        def execute(self, sql):
            assert database == "doris"
            assert sql == "SELECT n FROM t"
            return SimpleNamespace(rows=rows, columns=["n"], exec_ms=1)

    monkeypatch.setattr(run_reference, "make_client", ClickHouse)
    monkeypatch.setattr(run_reference, "make_doris_client", Doris)
    args = ["--run-id", "smoke", "--benchmark", str(benchmark)]
    if database == "clickhouse":
        args += ["--database", "clickhouse"]
    assert run_reference.main(args) == 0

    path = tmp_path / "runs" / "smoke" / "reference" / "q801.json"
    reference = json.loads(path.read_text())
    assert reference["rows"] == rows
    assert reference["row_count"] == 125
    assert reference["capture"] == "complete"
