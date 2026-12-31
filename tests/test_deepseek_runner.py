import subprocess

from benchmarks.text_to_sql.runners import deepseek


def test_deepseek_uses_codex_with_doris_prompt_and_keeps_evidence(tmp_path, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "fixture-key")
    monkeypatch.setenv("CAPPY_TOKEN", "unrelated")
    stdout = b'{"type":"item.completed","item":{"type":"agent_message","text":"SELECT 1"}}\n'

    def invoke(command, **kwargs):
        assert command[:2] == ["codex", "exec"]
        assert 'model_providers.deepseek.wire_api="responses"' in command
        assert "--ignore-user-config" in command
        assert kwargs["env"]["DEEPSEEK_API_KEY"] == "fixture-key"
        assert "CAPPY_TOKEN" not in kwargs["env"]
        assert b"Apache Doris SQL expert" in kwargs["input"]
        return subprocess.CompletedProcess(command, 0, stdout, b"")

    monkeypatch.setattr(deepseek.subprocess, "run", invoke)

    result = deepseek.generate("Count", "DDL", None, "doris", tmp_path, 180)

    assert result["sql"] == "SELECT 1"
    assert (tmp_path / "codex.jsonl").read_bytes() == stdout


def test_astra_uses_only_its_own_key(tmp_path, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "unrelated")
    monkeypatch.setenv("KIMI_API_KEY", "unrelated")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    def invoke(command, **kwargs):
        assert command[command.index("-m") + 1] == "gpt-6.3-astra"
        assert 'model_providers.astra.env_key="OPENAI_API_KEY"' in command
        assert kwargs["env"]["OPENAI_API_KEY"] == "test-key"
        assert {"DEEPSEEK_API_KEY", "KIMI_API_KEY"}.isdisjoint(kwargs["env"])
        assert b"SEMANTIC LAYER" in kwargs["input"]
        stdout = b'{"type":"item.completed","item":{"type":"agent_message","text":"SELECT 1"}}\n'
        return subprocess.CompletedProcess(command, 0, stdout, b"")

    monkeypatch.setattr(deepseek.subprocess, "run", invoke)
    result = deepseek.generate(
        "Count", "DDL", "Metrics", "doris", tmp_path, 180, model=deepseek.ASTRA
    )
    assert result["model"] == "gpt-6.3-astra"
