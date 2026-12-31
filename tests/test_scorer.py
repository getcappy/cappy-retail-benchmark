import json
from functools import partial

import pytest

from benchmarks.text_to_sql import paths, scorer
from benchmarks.text_to_sql.testset import write_json
from scripts import score_run


def test_original_score_one_signature_handles_successful_empty_results():
    empty = {"sql": "SELECT 1 WHERE 0", "rows": [], "row_count": 0}

    result = scorer.score_one(
        question="List matching rows", schema_text="DDL", reference=empty, candidate=empty
    )

    assert result.verdict == result.analytical_verdict == "pass"
    assert result.skipped_judge


@pytest.mark.parametrize(
    ("reference", "candidate", "expected"),
    [
        ({"error": "timeout"}, {"sql_error": "invalid query"}, "fail"),
        ({"error": "timeout"}, {}, "excluded"),
        ({}, {"error": {"kind": "infrastructure", "message": "connection lost"}}, "excluded"),
        ({}, {"sql_error": "invalid query"}, "fail"),
        ({}, {"sql": "SELECT 1"}, "excluded"),
    ],
)
def test_skips_judge_without_evaluable_input(reference, candidate, expected):
    result = scorer.score_one(
        question="Count", schema_text="DDL", reference=reference, candidate=candidate,
        judge=lambda prompt: pytest.fail("Unexpected judge call"),
    )

    assert result.verdict == result.analytical_verdict == expected
    assert result.skipped_judge


def test_reference_error_keeps_engine_detail():
    result = scorer.score_one(
        question="Count", schema_text="DDL", reference={"error": "timeout"}, candidate={}
    )

    assert result.reason == "reference_error: timeout"


@pytest.mark.parametrize("linked_data_key", ["linked_data", "results"])
def test_score_run_uses_the_same_evidence_for_all_runners(tmp_path, monkeypatch, linked_data_key):
    monkeypatch.setattr(paths, "REPO_ROOT", tmp_path)
    benchmark = tmp_path / "benchmark.json"
    schema = tmp_path / "schema.sql"
    schema.write_text("CREATE TABLE t (n INT)")
    question = {
        "id": 1, "question": "Get n", "expected_sql": "SELECT n FROM t",
        "order_required": False, "evaluation_mode": "open_analysis",
    }
    write_json(benchmark, {"questions": [question]})
    rows = {"sql": question["expected_sql"], "columns": ["n"], "rows": [[1]], "row_count": 1}
    run = tmp_path / "runs" / "all-runners"
    write_json(run / "reference" / "q01.json", {"question_id": 1, **rows})
    systems = ("claude_model_raw", "codex_model_raw", "deepseek_flash", "cappy")
    for system in systems[:-1]:
        write_json(run / system / "q01.json", rows)
    write_json(
        run / "cappy" / "q01.json",
        {"delivery": {"outputs": [{"type": "table", "result_id": "query"}],
                      linked_data_key: {"query": rows}}},
    )

    judge_output = {"strict_verdict": "pass", "analytical_verdict": "pass", "reason": "Matches."}
    raw = json.dumps({
        "model": "k3.2-flash", "status": "completed",
        "output": [{"type": "message", "content": [
            {"type": "output_text", "text": json.dumps(judge_output)}
        ]}],
    }).encode()

    monkeypatch.setenv("KIMI_API_KEY", "fixture")
    monkeypatch.setattr(scorer, "_invoke_api_judge", lambda url, key, body: raw)
    assert score_run.main([
        "--run-id", "all-runners", "--benchmark", str(benchmark), "--schema", str(schema),
    ]) == 0

    messages = []
    for system in systems:
        folder = run / "scoring" / system
        result = json.loads((folder / "q01.json").read_bytes())
        assert result["judge_protocol"] == scorer.ANALYTICAL_PROTOCOL
        assert result["judge_model"] == "k3.2-flash"
        assert result["verdict"] == result["analytical_verdict"] == "pass"
        request = json.loads((folder / "requests" / "q01" / "request.json").read_bytes())
        evidence = json.loads(request["input"][1]["content"])
        assert evidence["candidate"]["linked_data"]["query"]["rows"] == [[1]]
        assert evidence["policy"]["evaluation_mode"] == "open_analysis"
        assert evidence["policy"]["order_required"] is False
        messages.append(request["input"])
    assert all(message == messages[0] for message in messages[1:])


def test_resume_retries_only_judge_errors_and_preserves_attempts(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "REPO_ROOT", tmp_path)
    monkeypatch.setenv("KIMI_API_KEY", "fixture")
    root = tmp_path / "runs" / "resume"
    scores = root / "scoring" / "cappy"
    schema = tmp_path / "schema.sql"
    schema.write_text("CREATE TABLE t (n INT)")
    benchmark = tmp_path / "benchmark.json"
    write_json(benchmark, {"questions": [
        {"id": i, "question": f"Question {i}", "expected_sql": "SELECT n FROM t"}
        for i in range(1, 5)
    ]})
    for i in range(1, 5):
        rows = {"sql": "SELECT n FROM t", "columns": ["n"], "rows": [[i]], "row_count": 1}
        write_json(root / "reference" / f"q{i:02}.json", rows)
        write_json(root / "cappy" / f"q{i:02}.json", rows)
    for i, (verdict, reason) in enumerate([
        ("pass", "matches"), ("fail", "judge_error"), ("excluded", "candidate_capture_missing"),
    ], start=1):
        write_json(scores / f"q{i:02}.json", {
            "judge_model": scorer.KIMI_JUDGE_MODEL, "judge_protocol": scorer.ANALYTICAL_PROTOCOL,
            "verdict": verdict, "analytical_verdict": verdict, "reason": reason,
        })
    saved = {p: p.read_bytes() for p in scores.glob("q*.json")}
    calls = []

    def invoke(url, key, body):
        calls.append(body)
        if len(calls) <= 4:
            raise ConnectionError("disconnected")
        result = {"strict_verdict": "pass", "analytical_verdict": "pass", "reason": "Matches."}
        return json.dumps({
            "model": scorer.KIMI_JUDGE_MODEL, "status": "completed",
            "output": [{"type": "message", "content": [
                {"type": "output_text", "text": json.dumps(result)}
            ]}],
        }).encode()

    monkeypatch.setattr(scorer, "_invoke_api_judge", invoke)
    args = ["--run-id", "resume", "--benchmark", str(benchmark), "--schema", str(schema)]
    for _ in range(2):
        assert score_run.main(args) == 0
        assert json.loads((scores / "q04.json").read_bytes())["reason"] == "judge_error"
    assert score_run.main(args) == 0
    assert score_run.main(args) == 0
    assert len(calls) == 5 and len(set(calls)) == 1
    assert all(p.read_bytes() == data for p, data in saved.items())
    assert json.loads((scores / "q04.json").read_bytes())["verdict"] == "pass"
    archived = list((scores / "failed-attempts" / "q04").iterdir())
    assert len(archived) == 2
    for folder in archived:
        assert (folder / "requests/request.json").read_bytes() == calls[0]
        assert (folder / "requests/error-2.json").exists()
        assert json.loads((folder / "q04.json").read_bytes())["reason"] == "judge_error"
    assert not (scores / "requests/q04/error-1.json").exists()


def test_judges_use_the_same_delivery_evidence(tmp_path, monkeypatch):
    judge_output = {
        "strict_verdict": "fail",
        "analytical_verdict": "fail",
        "reason": "The required customer list was not delivered.",
    }
    monkeypatch.setenv("DEEPSEEK_API_KEY", "fixture")
    monkeypatch.setenv("KIMI_API_KEY", "kimi-fixture")
    monkeypatch.setattr(
        scorer,
        "_invoke_judge",
        lambda *args, **kwargs: (json.dumps({"structured_output": judge_output}).encode(), 0),
    )

    class Response:
        def __init__(self, data):
            self.data = data

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self):
            return json.dumps(self.data).encode()

    def invoke(request, **kwargs):
        if request.full_url == "https://api.kimi.com/coding/v1/responses":
            assert request.get_header("Authorization") == "Bearer kimi-fixture"
            body = json.loads(request.data)
            assert body["model"] in ("k3.1-pro", "k3.2-flash")
            assert body["text"]["format"]["schema"] == json.loads(scorer.JUDGE_JSON_SCHEMA)
            return Response({
                "model": body["model"],
                "status": "completed",
                "output": [
                    {"type": "reasoning"},
                    {"type": "message", "content": [
                        {"type": "output_text", "text": json.dumps(judge_output)},
                    ]},
                ],
                "usage": {"input_tokens": 10, "output_tokens": 20},
            })
        assert request.full_url == "https://api.deepseek.com/chat/completions"
        assert request.get_header("Authorization") == "Bearer fixture"
        assert json.loads(request.data)["model"] == "deepseek-flash"
        return Response(
                {
                    "model": "deepseek-flash",
                    "choices": [
                        {"finish_reason": "stop", "message": {"content": json.dumps(judge_output)}}
                    ],
                }
        )

    monkeypatch.setattr("urllib.request.urlopen", invoke)
    reference = {"sql": "SELECT n FROM t", "rows": [[42]], "columns": ["n"], "row_count": 1}
    candidate = {"delivery": {"parts": [{"type": "text", "text": "I ran a query."}], "results": {}}}
    messages = []
    for model in ("claude-sonnet-4-6", "deepseek-flash", "k3.1-pro", "k3.2-flash"):
        folder = tmp_path / model
        result = scorer.score_one(
            question="List the result", schema_text="DDL", reference=reference,
            candidate=candidate,
            judge=partial(scorer._call_judge_with_retry, folder=folder, model=model),
        )
        assert result.analytical_verdict == "fail"
        if model in scorer.KIMI_JUDGE_MODELS:
            assert (result.judge_tokens_in, result.judge_tokens_out) == (10, 20)
        request = json.loads((folder / "request.json").read_bytes())
        request_messages = request.get("input", request.get("messages"))
        assert request_messages[0]["content"].startswith(
            "You are grading a text-to-SQL system."
        )
        evidence = json.loads(request_messages[1]["content"])
        assert evidence["candidate"]["outputs"] == candidate["delivery"]["parts"]
        assert evidence["candidate"]["linked_data"] == {}
        assert "results" not in evidence["candidate"]
        system_prompt = request_messages[0]["content"]
        assert "Grade the final text, tables, charts and file contents" in system_prompt
        assert "delivery_verdict" not in system_prompt
        messages.append(request_messages)
    assert messages[0] == messages[1] == messages[2] == messages[3]


@pytest.mark.parametrize(
    ("name", "verdict", "tokens"),
    [("pass", "pass", (4200, 32)), ("fail", "fail", (4100, 28)),
     ("structured", "pass", (4200, 32))],
)
def test_original_judge_response_fixtures(fixtures_dir, name, verdict, tokens):
    result = scorer.parse_judge_output(
        (fixtures_dir / f"judge_response_{name}.json").read_bytes(), model=scorer.SONNET_JUDGE_MODEL
    )

    assert result.verdict == result.analytical_verdict == verdict
    assert (result.tokens_in, result.tokens_out) == tokens


def test_judge_schema_contains_only_binary_verdicts():
    properties = json.loads(scorer.JUDGE_JSON_SCHEMA)["properties"]
    assert properties["strict_verdict"]["enum"] == ["pass", "fail"]
    assert properties["analytical_verdict"]["enum"] == ["pass", "fail"]


def test_invalid_judge_verdict_is_excluded_after_two_attempts(tmp_path, monkeypatch):
    response = {"structured_output": {
        "strict_verdict": "insufficient", "analytical_verdict": "pass", "reason": "Unknown."
    }}
    monkeypatch.setattr(scorer, "_invoke_judge", lambda prompt: (json.dumps(response).encode(), 0))
    query = {"sql": "SELECT 1 AS n", "columns": ["n"], "rows": [[1]], "row_count": 1}

    result = scorer.score_one(
        question="Count", schema_text="DDL", reference=query, candidate=query,
        judge=partial(
            scorer._call_judge_with_retry, folder=tmp_path, model=scorer.SONNET_JUDGE_MODEL
        ),
    )

    assert result.verdict == result.analytical_verdict == "excluded"
    assert result.reason == "judge_error"
    assert (tmp_path / "error-1.json").exists()
    assert (tmp_path / "error-2.json").exists()
