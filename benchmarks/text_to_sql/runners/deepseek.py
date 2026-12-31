"""Generate a single SQL query through an isolated Codex Responses provider."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time

from benchmarks.text_to_sql.doris_client import BenchmarkDorisClient
from benchmarks.text_to_sql.runners.claude_raw import strip_sql_fences

MODEL = "deepseek-flash"
ASTRA = "gpt-6.3-astra"
PROVIDERS = {
    MODEL: ("deepseek", "https://api.deepseek.com", "DEEPSEEK_API_KEY"),
    ASTRA: ("astra", "https://api.openai.com/v1", "OPENAI_API_KEY"),
}


def system_name(model):
    return "deepseek_flash" if model == MODEL else "codex_gpt_6_3_astra"


def _parse_jsonl_events(
    stdout: bytes,
) -> tuple[str | None, int, int, str | None]:
    """Return (agent_message, input_tokens, output_tokens, fail_reason).

    fail_reason is one of: None, "rate_limit", "shell_snapshot", "turn_failed:<msg>"
    Pulled from turn.failed events or item.completed type=error events.
    """
    text: str | None = None
    tin = tout = 0
    fail_reason: str | None = None
    for line in stdout.decode("utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        ev_type = ev.get("type")
        if ev_type == "item.completed":
            item = ev.get("item") or {}
            if item.get("type") == "agent_message" and text is None:
                text = item.get("text") or None
            elif item.get("type") == "error":
                msg = (item.get("message") or "")[:300]
                if "shell_snapshot" in msg or "snapshot" in msg.lower():
                    fail_reason = fail_reason or "shell_snapshot"
        elif ev_type == "turn.completed":
            usage = ev.get("usage") or {}
            tin = int(usage.get("input_tokens", 0) or 0)
            tout = int(usage.get("output_tokens", 0) or 0)
        elif ev_type == "turn.failed":
            err = ev.get("error") or {}
            msg = (err.get("message") or "")[:300]
            low = msg.lower()
            if "usage limit" in low or "rate limit" in low or "rate-limit" in low:
                fail_reason = "rate_limit"
            else:
                fail_reason = f"turn_failed:{msg[:120]}"
        elif ev_type == "error":
            msg = (ev.get("message") or "")[:300]
            low = msg.lower()
            if "usage limit" in low or "rate limit" in low:
                fail_reason = fail_reason or "rate_limit"
    return text, tin, tout, fail_reason

RAW_SYSTEM = (
    "You are a ClickHouse SQL expert. Given the schema below, write a single "
    "SQL SELECT query that answers the user's question. Output ONLY SQL — "
    "no markdown fences, no commentary, no explanation. Prefer ClickHouse-native "
    "functions (toYear, toMonth, toQuarter, sum, count, etc.)."
)

SEMANTIC_SYSTEM = (
    "You are a ClickHouse SQL expert. Given (1) a SEMANTIC LAYER markdown "
    "explaining business meaning of tables and metrics, and (2) the raw "
    "DDL, write a single SQL SELECT query that answers the user's question. "
    "Output ONLY SQL — no markdown fences, no commentary. Prefer "
    "ClickHouse-native functions. Follow the semantic-layer guidance — it "
    "supplies business context not derivable from DDL alone."
)


def _build_prompt(*, schema: str, question: str, semantic_md: str | None) -> str:
    if semantic_md is None:
        sysblock = RAW_SYSTEM
        body = f"{schema}\n\nQuestion: {question}"
    else:
        sysblock = SEMANTIC_SYSTEM
        body = (
            "# SEMANTIC LAYER\n\n"
            f"{semantic_md}\n\n"
            "# RAW DDL (authoritative for types)\n\n"
            f"{schema}\n\n"
            f"# Question: {question}"
        )
    return f"{sysblock}\n\n{body}"


def generate(question, schema, semantic, database, evidence, timeout, *, model=MODEL):
    provider, endpoint, key_name = PROVIDERS[model]
    prompt = _build_prompt(schema=schema, question=question, semantic_md=semantic)
    if database == "doris":
        instructions, body = prompt.split("\n\n", 1)
        instructions = instructions.replace("ClickHouse", "Apache Doris")
        instructions = instructions.replace(
            " (toYear, toMonth, toQuarter, sum, count, etc.)",
            " (YEAR, MONTH, QUARTER, SUM, COUNT, etc.)",
        )
        prompt = instructions + "\n\n" + body
    prompt = "Answer directly from the supplied context. Do not call tools.\n\n" + prompt
    (evidence / "generation.prompt.txt").write_text(prompt, encoding="utf-8")
    command = [
        "codex",
        "exec",
        "--ignore-user-config",
        "--ephemeral",
        "--json",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "-c",
        'approval_policy="never"',
        "-c",
        'web_search="disabled"',
        "-c",
        'model_reasoning_effort="medium"',
        "-c",
        f'model_provider="{provider}"',
        "-c",
        f'model_providers.{provider}.name="{provider}"',
        "-c",
        f'model_providers.{provider}.base_url="{endpoint}"',
        "-c",
        f'model_providers.{provider}.env_key="{key_name}"',
        "-c",
        f'model_providers.{provider}.wire_api="responses"',
        "-m",
        model,
        "-",
    ]
    # Give the CLI only its provider key and the shell environment required to boot.
    env = {
        key: os.environ[key]
        for key in (
            "PATH",
            "HOME",
            "TMPDIR",
            "LANG",
            "TERM",
            "SHELL",
            key_name,
        )
        if key in os.environ
    }
    started = time.perf_counter()
    try:
        with tempfile.TemporaryDirectory(prefix="benchmark-deepseek-") as workspace:
            proc = subprocess.run(
                command,
                cwd=workspace,
                input=prompt.encode(),
                env=env,
                capture_output=True,
                timeout=timeout,
                check=False,
            )
    except subprocess.TimeoutExpired as error:
        (evidence / "codex.jsonl").write_bytes(error.stdout or b"")
        (evidence / "codex.stderr.txt").write_bytes(error.stderr or b"")
        return {"error": {"kind": "infrastructure", "message": f"codex exec exceeded {timeout}s"}}
    (evidence / "codex.jsonl").write_bytes(proc.stdout)
    (evidence / "codex.stderr.txt").write_bytes(proc.stderr)
    message, tin, tout, error = _parse_jsonl_events(proc.stdout)
    if proc.returncode or not message:
        message = error or f"codex exec exited {proc.returncode} without an answer"
        return {"error": {"kind": "infrastructure", "message": message}}
    sql = strip_sql_fences(message)
    return {
        "model": model,
        "sql": sql,
        "tokens_in": tin,
        "tokens_out": tout,
        "latency_ms_gen": round((time.perf_counter() - started) * 1000),
    }


def execute(sql: str, doris_client: BenchmarkDorisClient | None = None):
    """Use benchmark read-only credentials and preserve the complete result."""
    if not re.match(r"^\s*(?:SELECT|WITH)\b", sql, re.I):
        raise ValueError("Generated output is not a SELECT or WITH query")
    if doris_client is not None:
        result = doris_client.execute(sql)
        return result.rows, result.columns, result.exec_ms

    from benchmarks.text_to_sql.clickhouse_client import make_client

    # The client slices an in-memory result, whose length cannot exceed sys.maxsize.
    result = make_client().execute(sql, timeout_s=30, row_cap=sys.maxsize)
    return result.rows, result.columns, result.exec_ms
