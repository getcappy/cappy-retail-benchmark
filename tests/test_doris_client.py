"""Doris client tests. Set Doris connection env vars to enable the live check."""

import os
from contextlib import nullcontext
from unittest.mock import Mock, call

import pytest

from benchmarks.text_to_sql import doris_client


def test_execute_preserves_all_rows_and_session_limits(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DORIS_HOST=doris.example\nDORIS_PORT=9030\nDORIS_USER=reader\n"
        "DORIS_PASSWORD=fixture-password\nDORIS_DATABASE=retail\nDORIS_CONNECTION_TIMEOUT=12\n"
    )
    for name in ("HOST", "PORT", "USER", "PASSWORD", "DATABASE", "CONNECTION_TIMEOUT"):
        monkeypatch.setenv(f"DORIS_{name}", "")
        monkeypatch.delenv(f"DORIS_{name}")
    config = doris_client.load_doris_config(env_file)
    client = doris_client.make_client(config)
    cursor = Mock(column_names=("value",))
    cursor.fetchall.return_value = [(n,) for n in range(125)]
    connection = Mock()
    connection.cursor.return_value = nullcontext(cursor)

    def connect(**options):
        assert options == {
            "host": "doris.example", "port": 9030, "user": "reader",
            "password": "fixture-password", "database": "retail", "connection_timeout": 12,
        }
        return nullcontext(connection)

    monkeypatch.setattr(doris_client, "_connect", connect)

    result = client.execute("SELECT value FROM test_data")

    assert result.rows == [[n] for n in range(125)]
    assert result.columns == ["value"]
    assert cursor.execute.call_args_list == [
        call("SET query_timeout = 30"),
        call("SET exec_mem_limit = 10000000000"),
        call("SET enable_spill = true"),
        call("SELECT value FROM test_data"),
    ]


@pytest.mark.skipif(not os.getenv("DORIS_HOST"), reason="requires Doris env vars (.env)")
def test_live_doris_select():
    client = doris_client.make_client()

    assert client.ping()
    result = client.execute("SELECT 1 AS value")
    assert result.rows == [[1]]
    assert result.columns == ["value"]
