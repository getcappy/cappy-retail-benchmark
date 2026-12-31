"""Run a private Cappy server and the benchmark in one disposable container."""

import argparse
import csv
import hashlib
import http.cookiejar
import json
import os
import platform
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
RUNS = ROOT / "runs"
URL = "http://localhost:5005"
VERSION = "26.6.1"
DEFAULT_JUDGE = "k3.2-flash"
JUDGES = {DEFAULT_JUDGE: "Kimi K3.2 Flash", "deepseek-flash": "DeepSeek Flash"}
CHECKSUMS = {
    "arm64": "04ff5259aa95f97a28af0a4eef341023501797ed93d21294e279c49db5134fba",
    "x64": "a4748d3733b286033cf1e1e833700fbcb7b8c564bbb0f6b0efdac9da688c14e6",
}
MAIN10 = [1, 10, 19, 29, 37, 50, 65, 77, 82, 98]
ICL20 = list(range(101, 121))
DATA_DESCRIPTION = (
    "Doris uses repaired Contoso v8. Restoring 284 missing products brought DimProduct "
    "from 2,233 to 2,517 keys. All rows in both sales tables match a product."
)


def start_cappy():
    # /bench itself is container-local. The host mounts start below it.
    if str(ROOT) != "/bench" or os.geteuid() != 0:
        raise RuntimeError("Use bash run.sh to start the Compose environment.")
    uid, gid = int(os.environ["BENCH_UID"]), int(os.environ["BENCH_GID"])
    os.chown(ROOT, uid, gid)
    ROOT.chmod(0o700)
    service_uid = 65534 if uid != 65534 else 65533
    home = Path(tempfile.mkdtemp(prefix="cappy-"))
    os.chown(home, service_uid, service_uid)

    # Verify the pinned Linux build before extracting, including cache hits.
    arch = {"aarch64": "arm64", "x86_64": "x64"}[platform.machine()]
    name = f"cappy-{VERSION}-linux-{arch}"
    archive = CACHE / f"{name}.tar.gz"
    if not archive.exists():
        print(f"Downloading {archive.name}")
        with tempfile.TemporaryDirectory(dir=CACHE) as working:
            partial = Path(working) / archive.name
            with (
                urllib.request.urlopen(
                    f"https://cappy.oss-cn-beijing.aliyuncs.com/release/{archive.name}", timeout=180
                ) as source,
                partial.open("wb") as tmp,
            ):
                shutil.copyfileobj(source, tmp)
            verify_package(partial, arch)
            os.chown(partial, uid, gid)
            partial.replace(archive)
    else:
        verify_package(archive, arch)
    # The server cannot traverse /bench or inherit the judge key. Pass the
    # verified archive as stdin rather than granting access to the cache.
    service = dict(
        user=service_uid,
        group=service_uid,
        extra_groups=[],
        env={"HOME": str(home), "PATH": os.environ["PATH"], "CAPPY_BIND_HOST": "127.0.0.1"},
    )
    with archive.open("rb") as stream:
        subprocess.run(
            ["tar", "-xzf", "-", "--no-same-owner"], stdin=stream, cwd=home, check=True, **service
        )
    server = subprocess.Popen(
        ["./bin/cappy", "start"],
        cwd=home / name,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        **service,
    )
    # The benchmark writes the output as the host user. Docker stops the
    # remaining server process when the one-off container exits.
    os.setgroups([])
    os.setgid(gid)
    os.setuid(uid)
    os.umask(0o077)
    return server


def verify_package(path, arch):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != CHECKSUMS[arch]:
            raise ValueError(f"Invalid Cappy archive: {path.name}")


def install():
    # Require wheel hashes from uv.lock for both PyPI and offline installs.
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    lines = []
    for pkg in lock["package"]:
        if "registry" not in pkg["source"] or pkg["name"] in {
            "colorama",
            "pytest",
            "pytest-asyncio",
            "pluggy",
            "ruff",
            "iniconfig",
        }:
            continue
        hashes = " ".join("--hash=" + wheel["hash"] for wheel in pkg["wheels"])
        lines.append(f"{pkg['name']}=={pkg['version']} {hashes}")
    requirements = Path("/tmp/requirements.txt")
    requirements.write_text("\n".join(lines))
    wheels = CACHE / "wheels"
    options = ["--no-index", "--find-links", str(wheels)] if wheels.is_dir() else []
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--quiet",
            "--target=/tmp/deps",
            "--cache-dir=/bench/cache/pip",
            "--only-binary=:all:",
            "--require-hashes",
            "-r",
            str(requirements),
            *options,
        ],
        check=True,
    )
    sys.path[:0] = [str(ROOT), "/tmp/deps"]
    os.environ["PYTHONPATH"] = "/tmp/deps"


def provision(key, server):
    # Only provision the fresh loopback instance created by this batch.
    from benchmarks.text_to_sql.runners.cappy import NoRedirect

    client = urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        NoRedirect(),
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),
    )
    for _ in range(300):
        if server.poll() is not None:
            raise RuntimeError(f"Cappy exited before startup (status {server.returncode})")
        try:
            with client.open(URL + "/api/trpc/system.getPublicConfig", timeout=3) as response:
                json.load(response)
            break
        except (OSError, ValueError):
            time.sleep(2)
    else:
        raise RuntimeError("Cappy failed to start. Check the Cappy container log.")

    def post(path, data):
        request = urllib.request.Request(
            URL + path,
            data=json.dumps(data).encode(),
            headers={"Origin": URL, "Content-Type": "application/json"},
        )
        with client.open(request, timeout=30) as response:
            return json.load(response)

    account = {"email": "benchmark@contoso.example", "password": secrets.token_urlsafe(26)}
    post("/api/auth/sign-up/email", {**account, "name": "Retail Benchmark"})
    post("/api/auth/sign-in/email", account)
    code = post("/api/cli-auth/authorize", {})["code"]
    token = post("/api/cli-auth/token", {"code": code})["token"]
    if key:
        post(
            "/api/trpc/organization.upsertLlmConfig",
            {
                "json": {
                    "provider": "deepseek",
                    "enabledModels": ["deepseek-flash"],
                    "apiKey": key,
                }
            },
        )
    os.environ["CAPPY_TOKEN"] = token


def plan(full):
    # Never give the Main100 project the question-SQL pairs.
    if full:
        main = list(range(1, 101))
        return [
            ("main100", "cappy", main),
            ("main100", "cappy_schema_only", main),
            ("icl20", "cappy_schema_only", ICL20),
            ("icl20", "cappy_semantic", ICL20),
            ("icl20", "cappy_question_sql_pairs", ICL20),
        ]
    return [("main100", "cappy", MAIN10), ("icl20", "cappy_question_sql_pairs", ICL20)]


def report(results, output):
    # Check each verdict against its run summary before reporting.
    from scripts.reproduce import benchmark_for, validate_scores

    summary_rows = []
    rows = []
    judges = set()
    for suite, profile, ids, elapsed in results:
        run = output / f"{suite}-{profile}"
        summary = json.loads((run / "summary.json").read_text())
        judges.add(summary["judge_model"])
        questions = {q["id"]: q for q in json.loads(benchmark_for(suite).read_text())["questions"]}
        scores = {i: json.loads((run / "scoring/cappy" / f"q{i:02}.json").read_text()) for i in ids}
        validate_scores(scores, ids)
        if summary["question_ids"] != ids or summary["context"] != profile:
            raise ValueError(f"Unexpected inputs for {run.name}")
        for i, score in scores.items():
            if score["question_id"] != i:
                raise ValueError(f"Wrong score ID for q{i}")
            if score["judge_model"] != summary["judge_model"]:
                raise ValueError(f"Judge mismatch for {run.name} q{i}")
            rows.append(
                [
                    suite,
                    profile,
                    i,
                    questions[i]["question"],
                    score["analytical_verdict"],
                    score["verdict"],
                    score["reason"],
                    score["judge_model"],
                ]
            )
        counts = []
        for metric, key in (("analytical", "analytical_verdict"), ("strict", "verdict")):
            count = sum(s[key] == "pass" for s in scores.values())
            if count != summary[metric]:
                raise ValueError(f"Score mismatch for {run.name}")
            counts.append(f"{count}/{len(ids)} ({count / len(ids):.1%})")
        summary_rows.append(
            f"| {suite} | [{profile}]({run.name}/summary.json) | "
            f"{counts[0]} | {counts[1]} | {elapsed:.1f} s |"
        )
    if len(judges) != 1 or not judges.issubset(JUDGES):
        raise ValueError("Expected one supported judge across the batch")
    judge = judges.pop()
    with (output / "scores.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            ["suite", "profile", "qid", "question", "analytical", "strict", "reason", "judge_model"]
        )
        writer.writerows(rows)
    lines = [
        "# Cappy Retail Benchmark",
        "",
        f"Cappy {VERSION} | Apache Doris 4.1.5 | Answer model: DeepSeek Flash "
        f"| Judge: {JUDGES[judge]}",
        "",
        DATA_DESCRIPTION,
        "",
        "| Suite | Project | Analytical | Strict | Elapsed |",
        "|---|---|---:|---:|---:|",
        *summary_rows,
        "",
        "[Scores and judge reasons](scores.csv). Times include reference queries, "
        "answers and grading. Setup time is excluded.",
        "",
        "Analytical accepts equivalent answers. Strict checks row-level agreement.",
    ]
    if results[0][2] == MAIN10:
        lines.append(
            "Main10 samples two questions per tier to check the workflow. "
            "It does not estimate Main100 accuracy."
        )
    for suite, profile, qid, _, analytical, strict, reason, _judge in rows:
        if strict != "pass" or analytical != "pass":
            lines.append(
                f"\n- {suite} / {profile} / q{qid} | Analytical {analytical} / "
                f"Strict {strict} - {reason}"
            )
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(mode, judge_model=DEFAULT_JUDGE):
    check = mode == "--check"
    key = os.environ.pop("DEEPSEEK_API_KEY", "")
    kimi_key = os.environ.pop("KIMI_API_KEY", "")
    if not check:
        if not key.strip():
            raise SystemExit("Set DEEPSEEK_API_KEY in .env or the environment.")
        if judge_model == DEFAULT_JUDGE and not kimi_key.strip():
            raise SystemExit("Set KIMI_API_KEY or pass --judge-model deepseek-flash.")
        print(f"Answer model: DeepSeek Flash | Judge: {JUDGES[judge_model]}")

    print("[1/5] Start Cappy and install pinned dependencies")
    server = start_cappy()
    install()
    from scripts import setup_doris
    from scripts.reproduce import call

    print("[2/5] Restore 284 products, load 25 tables and verify totals")
    data = setup_doris.download("contoso-v8.zip", setup_doris.CONTRACT["archive"], cache=CACHE)
    products = setup_doris.download("DimProduct.zip", setup_doris.CONTRACT["product"], cache=CACHE)
    # Use shared loopback and keep the generated reader password in the container.
    setup_doris.load_data(
        data, products, sql_port=9030, load_port=8040, env_file=Path("/tmp/doris.env"), batch=True
    )
    print("[3/5] Create a temporary Cappy account and configure access")
    provision(None if check else key, server)
    if not check:
        if judge_model == "deepseek-flash":
            os.environ["DEEPSEEK_API_KEY"] = key
        else:
            os.environ["KIMI_API_KEY"] = kimi_key
    cases = plan(mode == "--full")
    results = []
    print("[4/5] Verify project contexts" if check else "[4/5] Collect and grade answers")
    for suite, profile, ids in cases:
        run_id = f"{suite}-{profile}"
        call("reproduce.py", "init", profile, "--name", run_id)
        if not check:
            started = time.monotonic()
            call(
                "reproduce.py",
                "run",
                suite,
                profile,
                "--ids",
                ",".join(map(str, ids)),
                "--workers",
                "4",
                "--judge-model",
                judge_model,
                "--run-id",
                run_id,
            )
            results.append((suite, profile, ids, time.monotonic() - started))
    print("[5/5] Write report")
    if check:
        (RUNS / "report.md").write_text(
            "# Environment check passed\n\nVerified repaired data and both Cappy "
            f"contexts. No model calls were made.\n\n{DATA_DESCRIPTION}\n",
            encoding="utf-8",
        )
    else:
        report(results, RUNS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--judge-model", choices=JUDGES, default=DEFAULT_JUDGE)
    modes = parser.add_mutually_exclusive_group(required=True)
    for flag in ("--check", "--quick", "--full"):
        modes.add_argument(flag, dest="mode", action="store_const", const=flag)
    args = parser.parse_args()
    run(args.mode, args.judge_model)
