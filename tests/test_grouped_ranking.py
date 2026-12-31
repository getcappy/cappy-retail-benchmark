import json

import pytest

from benchmarks.text_to_sql.scorer import build_judge_user_prompt, compare_complete, csv_result

SQL = """
WITH ranked AS (
    SELECT team, member, points,
           ROW_NUMBER() OVER (PARTITION BY team ORDER BY points DESC) AS position
    FROM results
)
SELECT team, member, ROUND(points, 2) AS score
FROM ranked WHERE position <= 2 ORDER BY team, position
"""
GOLD = {
    "sql": SQL,
    "columns": ["team", "member", "score"],
    "rows": [["A", "A1", "3.20"], ["A", "A2", "2.10"], ["B", "B1", "9.50"], ["B", "B2", "1.00"]],
    "row_count": 4,
    "capture": "complete",
}
CSV = "team,member,amount\nB,B1,9.499\nB,B2,1.00\nA,A1,3.201\nA,A2,2.1\n"


def test_grouped_ranking_verifies_every_position_within_each_group():
    candidate = {"outputs": [{"type": "file", "path": "result.csv", "csv": CSV}]}
    evidence = json.loads(build_judge_user_prompt("Top two per team", "", GOLD, candidate, 1))
    coverage = evidence["coverage"]
    assert coverage["comparison"]["result.csv"] == "grouped_match"
    assert coverage["column_mapping"]["result.csv"]["score"] == "amount"
    assert coverage["grouped_order"]["result.csv"] == {
        "group": "team",
        "groups": 2,
        "display_decimals": {"score": 2},
    }


@pytest.mark.parametrize(
    "data",
    [
        CSV.replace("A,A1,3.201\nA,A2,2.1", "A,A2,2.1\nA,A1,3.201"),
        CSV.replace("B,B1", "A,B1"),
        CSV.replace("B,B2", "B,B1"),
        CSV.replace("9.499", "9.4949"),
        CSV.replace("9.499", "NaN"),
        CSV.replace("A,A2,2.1\n", ""),
        CSV.replace("A,A2,2.1", "A,A2,"),
    ],
)
def test_invalid_grouped_result_is_not_verified(data):
    assert compare_complete(GOLD, csv_result(data), True) == "unverified"


@pytest.mark.parametrize(
    "sql",
    [
        SQL.replace("PARTITION BY team", ""),
        SQL.replace("ORDER BY team, position", "ORDER BY score DESC"),
        SQL.replace("ROUND(points, 2)", "points"),
        "SELECT not_valid( PARTITION BY",
    ],
)
def test_only_partitioned_rankings_and_explicit_rounding_allow_the_fallback(sql):
    assert compare_complete({**GOLD, "sql": sql}, csv_result(CSV), True) == "unverified"
