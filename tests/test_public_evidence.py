import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from scripts import cappy_login, public_evidence, run_cappy


def test_frozen_inputs(capsys):
    public_evidence.audit()
    text = capsys.readouterr().out
    assert "260 Cappy answers across 5 conditions." in text


def test_context_drift_is_detected(monkeypatch):
    monkeypatch.setattr(public_evidence, "documents", lambda _: {"agent.md": "changed"})
    with pytest.raises(ValueError, match="Context changed"):
        public_evidence.check_context(
            {"context": "cappy", "context_sha256": "old", "experiment": "test"}
        )


def test_same_total_swapped_verdict_is_detected(monkeypatch):
    real_digest = public_evidence.digest
    folder = public_evidence.DATA / "main100"
    first, second = folder / "q01.json", folder / "q20.json"
    changed = {}
    for path, other in [(first, second), (second, first)]:
        entry = public_evidence.load_json(path)
        arm = entry["arms"]["cappy-sem"]
        replacement = public_evidence.load_json(other)["arms"]["cappy-sem"]["analytical_verdict"]
        assert arm["analytical_verdict"] != replacement
        arm["analytical_verdict"] = replacement
        changed[path] = public_evidence.sha(json.dumps(entry, ensure_ascii=False, indent=2) + "\n")

    monkeypatch.setattr(public_evidence, "digest", lambda p: changed.get(p) or real_digest(p))
    with pytest.raises(ValueError, match="Release checksum mismatch"):
        public_evidence.audit()


def test_inspect_includes_only_selected_answer_and_shared_reference(capsys):
    args = SimpleNamespace(suite="main100", id=29, arm="cappy-sem")
    public_evidence.inspect_question(args)
    entry = json.loads(capsys.readouterr().out)
    assert entry["question_id"] == 29 and entry["reference"]["sql"]
    assert set(entry["arms"]) == {"cappy-sem"}
    answer = entry["arms"]["cappy-sem"]
    assert answer["outputs"] and answer["results"]
    assert not {"judge_input", "steps", "prompt_sha256"} & answer.keys()


def test_login_callback_rejects_foreign_state():
    assert cappy_login.callback("/callback?state=wrong&code=abc", "ok") is None
    assert cappy_login.callback("/callback?state=ok&error=denied", "ok") == ""
    assert cappy_login.callback("/callback?state=ok&code=abc", "ok") == "abc"


@pytest.mark.parametrize("empty", [True, False])
def test_only_empty_stream_interruption_is_retried(tmp_path, empty):
    app = Mock()
    delivered = {"delivery": {"outputs": [{"type": "text", "text": "answer"}]}}
    first = {"empty_interruption": True} if empty else delivered
    app.collect.side_effect = [first, delivered]
    assert run_cappy.collect_answer(app, "q", tmp_path, "m", 10) == delivered
    assert app.collect.call_count == (2 if empty else 1)
