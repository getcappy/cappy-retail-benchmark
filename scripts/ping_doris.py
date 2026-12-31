"""Check Doris connectivity using the benchmark environment."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchmarks.text_to_sql.doris_client import make_client


def main() -> int:
    try:
        client = make_client()
        if client.ping():
            print("Doris OK")
            return 0
    except Exception as exc:
        print(f"Doris ping failed: {exc}", file=sys.stderr)
        return 1

    print("Doris ping failed: unexpected SELECT 1 result", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
