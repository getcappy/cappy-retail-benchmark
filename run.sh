#!/usr/bin/env bash
# Run from any directory with Bash and Docker Compose v2+. No local Python needed.
set -euo pipefail
cd "$(dirname "$0")"
umask 077

# 1. Select the workload before provisioning services.
usage() {
  echo 'Usage: bash run.sh --full [--judge-model deepseek-flash]'
  echo '  --full   Run all five Cappy conditions (260 paid answers and grading).'
  echo '  --judge-model deepseek-flash   Use DeepSeek for both answering and grading.'
  echo '  Default judge: k3.2-flash (requires KIMI_API_KEY).'
  echo '  --quick  Run a smaller deployment test (30 paid answers and grading).'
  echo '  --check  Validate the deployment without calling models.'
}
[[ $# -ge 1 ]] || { usage >&2; exit 2; }
mode=$1
shift
judge=k3.2-flash
if [[ $# -gt 0 ]]; then
  if [[ $# -ne 2 || $1 != --judge-model || $mode == --check ]]; then
    usage >&2
    exit 2
  fi
  case "$2" in
    deepseek-flash) judge=$2; export KIMI_API_KEY='' ;;
    k3.2-flash) judge=$2 ;;
    *) usage >&2; exit 2 ;;
  esac
fi
case "$mode" in
  --full) echo 'Running the full benchmark (260 paid answers and grading).' ;;
  --quick) echo 'Running the deployment test (30 paid answers and grading).' ;;
  --check)
    echo 'Checking data and projects without model calls.'
    export DEEPSEEK_API_KEY='' KIMI_API_KEY=''
    ;;
  -h|--help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac
docker compose version >/dev/null
docker info >/dev/null

# 2. Use a separate project and ephemeral loopback ports for each batch.
export DORIS_SQL_HOST_PORT=0 DORIS_LOAD_HOST_PORT=0
export BENCH_BATCH="$(date -u +%Y%m%d-%H%M%S)-$$"
export BENCH_UID="$(id -u)" BENCH_GID="$(id -g)"
out="runs/compose/$BENCH_BATCH"
mkdir -p runs/compose runs/setup-cache
mkdir "$out"
project="contoso-semantic-layer-benchmark-$BENCH_BATCH"
compose=(docker compose -f compose.yaml -p "$project" --profile benchmark)
echo "Output directory: $out"

# 3. Try both Kaggle endpoints on the host. The container verifies the archive
#    against the data manifest and downloads it itself when curl is unavailable.
archive=runs/setup-cache/contoso-v8.zip
if [[ ! -f "$archive" ]] && command -v curl >/dev/null; then
  echo 'Downloading Contoso v8 (465 MiB)...'
  for base in https://www.kaggle.com/api/v1 https://api.kaggle.com/v1; do
    if curl -q -fsSL --connect-timeout 20 --max-time 900 --speed-limit 131072 --speed-time 40 \
        "$base/datasets/download/bhanuthakurr/cleaned-contoso-dataset?datasetVersionNumber=8" \
        -o "$out/download.partial"; then
      mv "$out/download.partial" "$archive"
      break
    fi
    echo 'Retrying from another source.'
  done
fi

# 4. Clean up only this batch, including on failure. Keep the report and cache.
cleanup() {
  status=$?
  if ((status != 0)); then
    echo "Run failed. Check $out and terminal output." >&2
  fi
  if ! "${compose[@]}" down --volumes --timeout 15; then
    echo "Check project $project." >&2
    status=1
  fi
  exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT TERM

# 5. Start one database. Cappy connects over shared loopback.
"${compose[@]}" up -d doris

# 6. Run the benchmark directly in the second container. The script starts Cappy,
#    repairs DimProduct, verifies projects, collects answers, grades and reports.
"${compose[@]}" run --rm -T --no-deps cappy \
  python -u /bench/scripts/compose_benchmark.py "$mode" --judge-model "$judge"
echo "Report: $out/report.md"
