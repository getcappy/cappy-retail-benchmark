"""Bootstrap a dedicated, local Contoso database or verify an existing one."""

from __future__ import annotations

import csv
import hashlib
import http.client
import io
import json
import math
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

import mysql.connector
from dotenv import dotenv_values, set_key

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchmarks.text_to_sql.config import REPO_ROOT
from benchmarks.text_to_sql.doris_client import make_client
from benchmarks.text_to_sql.testset import load_json

CONTRACT = load_json(REPO_ROOT / "fixtures/doris_data.json")
CACHE = REPO_ROOT / "runs/setup-cache"
LOCAL_ENV = REPO_ROOT / "runs/doris.env"


def download(name, source, *, cache=CACHE):
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / name
    if not path.exists():
        print(f"Downloading {name}", flush=True)
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as temp:
            partial = Path(temp.name)
            try:
                with urllib.request.urlopen(source["url"], timeout=120) as response:
                    shutil.copyfileobj(response, temp)
            except Exception:
                partial.unlink(missing_ok=True)
                raise
        if checksum(partial) != source["sha256"]:
            partial.unlink()
            raise ValueError(f"Download checksum mismatch for {name}. See README for local cache.")
        partial.replace(path)
    elif checksum(path) != source["sha256"]:
        raise ValueError(f"Checksum mismatch for {path}. Move the file aside and retry.")
    return path


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def restored_products(original, existing):
    # Map the original 32-column export to the cleaned 22-column product schema.
    indexes = (0, *range(2, 13), *range(16, 25), 26)
    with zipfile.ZipFile(original) as archive:
        for name in sorted(archive.namelist()):
            for line in archive.read(name).decode("utf-8").splitlines():
                row = line.split("|")
                if len(row) != 32:
                    raise ValueError(f"Unexpected product layout in {name}")
                if row[0] not in existing:
                    yield [row[i].strip() for i in indexes]


def prepare_table(archive, original, table, ddl, path):
    with archive.open(f"{table}.csv") as stream:
        if table.startswith("Fact"):
            # Fact CSVs have no nullable empty cells in the pinned export.
            with path.open("wb") as dest:
                shutil.copyfileobj(stream, dest)
            return
        rows = csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))
        header = next(rows)
        records = list(rows)
    if table == "DimProduct":
        keys = {row[0] for row in records}
        if len(keys) != 2233:
            raise ValueError("Unexpected base product population")
        records.extend(restored_products(original, keys))
        if len(records) != 2517 or {int(row[0]) for row in records} != set(range(1, 2518)):
            raise ValueError("Invalid restored ProductKeys")
        print(f"DimProduct: restored {len(records) - len(keys)} missing products (2,233 -> 2,517).")
    columns = re.findall(r"^  `([^`]+)` (\w+) (NOT NULL|NULL)", ddl, re.M)
    if len(columns) != len(header):
        raise ValueError(f"Unexpected column count for {table}")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([col[0] for col in columns])
        for row in records:
            if table == "DimCustomer":
                row[0] = "0"  # Match the unused RowNum field in the original import.
            for index, (value, (_, _, nullable)) in enumerate(zip(row, columns, strict=True)):
                row[index] = value.strip()
                if not row[index] and nullable == "NULL":
                    row[index] = r"\N"
            writer.writerow(row)


def stream_load(table, path, port):
    # Connect directly to the local backend. Never forward credentials on redirects.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1800)
    headers = {
        "Authorization": "Basic cm9vdDo=",  # Local all-in-one image starts with root / empty.
        "format": "csv_with_names",
        "column_separator": ",",
        "enclose": '"',
        "escape": '"',
        "trim_double_quotes": "true",
        "strict_mode": "true",
        "max_filter_ratio": "0",
        "timeout": "1700",
        "Content-Length": str(path.stat().st_size),
        "label": f"contoso_v8_{table}_{checksum(path)[:16]}",
        "Expect": "100-continue",
    }
    try:
        with path.open("rb") as source:
            conn.request("PUT", f"/api/retail/{table}/_stream_load", source, headers)
        response = conn.getresponse()
        result = json.load(response)
        if response.status != 200 or result.get("Status") not in ("Success", "Publish Timeout"):
            raise RuntimeError(f"Load failed for {table}: {result}")
    finally:
        conn.close()


def local_connection(port):
    for _ in range(120):
        try:
            conn = mysql.connector.connect(
                host="127.0.0.1", port=port, user="root", connection_timeout=3
            )
            with conn.cursor() as cursor:
                cursor.execute("SHOW BACKENDS")
                rows = cursor.fetchall()
                alive = cursor.column_names.index("Alive")
                # A heartbeat can precede the disk report needed for tablet creation.
                capacity = cursor.column_names.index("TotalCapacity")
                if any(
                    str(row[alive]).lower() in ("true", "1")
                    and re.search(r"[1-9]", str(row[capacity]))
                    for row in rows
                ):
                    return conn
            conn.close()
        except mysql.connector.Error:
            pass
        time.sleep(2)
    raise RuntimeError("Doris did not become ready. Check docker compose logs doris.")


def verify():
    client = make_client()
    for table, expected in CONTRACT["tables"].items():
        actual = client.execute(f"SELECT COUNT(*) FROM retail.`{table}`").rows[0][0]
        if actual != expected:
            raise ValueError(f"{table}: expected {expected} rows, got {actual}")
    # Sum in fixed precision to avoid parallel floating-point accumulation drift.
    checks = [
        ("SELECT COUNT(DISTINCT ProductKey) FROM retail.DimProduct", 2517),
        (
            "SELECT SUM(CAST(SalesAmount AS DECIMAL(30,4))) FROM retail.FactOnlineSales",
            2718202629.81,
        ),
        (
            "SELECT SUM(CAST(SalesAmount AS DECIMAL(30,4))) FROM retail.FactSales",
            12413657608.89,
        ),
        ("SELECT SUM(OnHandQuantity) FROM retail.FactInventory", 131294094),
    ]
    for query, expected in checks:
        actual = client.execute(query).rows[0][0]
        if not math.isclose(actual, expected, rel_tol=0, abs_tol=0.02):
            raise ValueError(f"{query}: expected {expected}, got {actual}")
    for table in ("FactSales", "FactOnlineSales"):
        missing = client.execute(
            f"SELECT COUNT(*) FROM retail.{table} f LEFT ANTI JOIN retail.DimProduct p "
            "ON f.ProductKey = p.ProductKey"
        ).rows[0][0]
        if missing:
            raise ValueError(f"{table}: {missing} sales rows have no matching product")
    print("All rows in FactSales and FactOnlineSales match a product.")
    print("Verified 25 tables, 34,326,475 rows, 2,517 products and control totals.")


def published_port(container_port):
    address = subprocess.check_output(
        ["docker", "compose", "port", "doris", str(container_port)], cwd=REPO_ROOT, text=True
    )
    return int(address.strip().rsplit(":", 1)[1])


def setup():
    archive = download("contoso-v8.zip", CONTRACT["archive"])
    original = download("DimProduct.zip", CONTRACT["product"])
    subprocess.run(["docker", "compose", "up", "-d", "doris"], cwd=REPO_ROOT, check=True)
    load_data(archive, original, sql_port=published_port(9030), load_port=published_port(8040))


def configure_batch_queries(cursor):
    """Limit per-query parallelism only on the disposable Compose server."""
    cursor.execute("SET GLOBAL parallel_pipeline_task_num = 1")
    cursor.execute("SET GLOBAL enable_spill = true")


def load_data(archive, original, *, sql_port, load_port, env_file=LOCAL_ENV, batch=False):
    """Load and verify an already started, dedicated local Doris instance."""
    ddl = (REPO_ROOT / "fixtures/retail_schema_doris.sql").read_text()
    tables = dict(re.findall(r"(CREATE TABLE internal\.retail\.`(\w+)`.*?);", ddl, re.S))
    if set(tables.values()) != CONTRACT["tables"].keys():
        raise ValueError("Doris schema and source table manifest differ")
    with (
        local_connection(sql_port) as conn,
        conn.cursor() as cursor,
        zipfile.ZipFile(archive) as data,
    ):
        cursor.execute("CREATE DATABASE IF NOT EXISTS retail")
        for statement, table in tables.items():
            create = statement.replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1)
            cursor.execute(create + ' PROPERTIES ("replication_num"="1")')
            cursor.execute(f"SELECT COUNT(*) FROM retail.`{table}`")
            count = cursor.fetchall()[0][0]
            if count == CONTRACT["tables"][table]:
                continue
            if count:
                raise ValueError(f"{table} already has {count} rows. Refusing to append.")
            print(f"Loading {table}", flush=True)
            with tempfile.TemporaryDirectory(dir=archive.parent) as work:
                csv_path = Path(work) / f"{table}.csv"
                prepare_table(data, original, table, statement, csv_path)
                stream_load(table, csv_path, load_port)
        if not env_file.exists():
            password = secrets.token_hex(20)
            with os.fdopen(
                os.open(env_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w"
            ) as f:
                f.write(f"DORIS_HOST=127.0.0.1\nDORIS_PORT={sql_port}\nDORIS_DATABASE=retail\n")
                f.write(f"DORIS_USER=contoso_reader\nDORIS_PASSWORD={password}\n")
        reader = dotenv_values(env_file)
        password = reader["DORIS_PASSWORD"]
        if not re.fullmatch("[0-9a-f]{40}", password):
            raise ValueError("Invalid local reader configuration")
        cursor.execute(f"CREATE USER IF NOT EXISTS 'contoso_reader'@'%' IDENTIFIED BY '{password}'")
        cursor.execute("GRANT SELECT_PRIV ON internal.retail.* TO 'contoso_reader'@'%'")
        if batch:
            configure_batch_queries(cursor)
        if reader.get("DORIS_PORT") != str(sql_port):
            set_key(env_file, "DORIS_PORT", str(sql_port), quote_mode="never")
    os.environ.update(dotenv_values(env_file))
    verify()


if __name__ == "__main__":
    setup()
