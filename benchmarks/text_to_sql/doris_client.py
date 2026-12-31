"""Thin wrapper over the MySQL connector for Doris benchmarks."""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any

from benchmarks.text_to_sql.config import DorisConfig, load_doris_config

CONNECTION_ERROR_CODES = frozenset({1045, 1049, 2002, 2003, 2006, 2013, 2055})


@dataclass(frozen=True)
class ExecResult:
    rows: list[list[Any]]
    columns: list[str]
    exec_ms: int


def _connect(**options):
    import mysql.connector

    return mysql.connector.connect(**options, read_timeout=45, write_timeout=15)


class BenchmarkDorisClient:
    def __init__(self, config: DorisConfig) -> None:
        self._options = asdict(config)

    def execute(self, sql: str, *, timeout_s: int = 30) -> ExecResult:
        """Run a query and keep all rows for the judge."""
        started = time.perf_counter()
        with _connect(**self._options) as client, client.cursor() as cursor:
            cursor.execute(f"SET query_timeout = {timeout_s}")
            cursor.execute("SET exec_mem_limit = 10000000000")
            cursor.execute("SET enable_spill = true")
            cursor.execute(sql)
            rows = [list(row) for row in cursor.fetchall()]
            columns = list(cursor.column_names)
        return ExecResult(rows, columns, round((time.perf_counter() - started) * 1000))

    def ping(self) -> bool:
        with _connect(**self._options) as client, client.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)


def make_client(config: DorisConfig | None = None) -> BenchmarkDorisClient:
    return BenchmarkDorisClient(config or load_doris_config())
