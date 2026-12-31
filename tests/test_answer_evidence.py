import io
import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from benchmarks.text_to_sql.runners.cappy import Cappy, delivered_outputs
from benchmarks.text_to_sql.scorer import build_judge_user_prompt, compare_complete, query_candidate


def test_one_sql_uses_the_same_contract_and_preserves_capture():
    raw = {"sql": "SELECT 1", "columns": ["n"], "rows": [[1]], "row_count": 1}
    payload = json.loads(build_judge_user_prompt("Count", "DDL", raw, query_candidate(raw)))
    assert payload["candidate"]["outputs"] == [{"type": "table", "result_id": "query"}]
    assert payload["coverage"]["reference"] == "unknown"


def test_full_match_keeps_duplicates_and_ignores_extra_diagnostics():
    reference = {"columns": ["n"], "rows": [[1], [1]], "row_count": 2, "capture": "complete"}
    candidate = {
        "columns": ["n", "label"],
        "rows": [[1, "a"], [1, "b"]],
        "row_count": 2,
        "capture": "complete",
    }
    assert compare_complete(reference, candidate, False) == "full_match"
    assert compare_complete(reference, {**candidate, "capture": "capped"}, False) == "incomplete"
    assert (
        compare_complete(reference, {**candidate, "rows": [[1, "a"], [2, "b"]]}, False)
        == "mismatch"
    )


def file_evidence(content, *, ordered=False):
    reference = {
        "columns": ["team", "mean_hours"],
        "rows": [["A", 2.5], ["B", 4], ["B", 4]],
        "row_count": 3,
        "capture": "complete",
    }
    candidate = {"outputs": [{"type": "file", "path": "hours.csv", "csv": content}]}
    question = {"question": "Average hours by team", "order_required": ordered}
    return json.loads(build_judge_user_prompt(question, "DDL", reference, candidate, maximum=1))


def test_csv_aliases_verify_entire_rows_and_expose_the_projection():
    text = "team,total,avg_per_event\nB,20,4.0\nA,10,2.5\nB,20,4\n"
    evidence = file_evidence(text)
    table = evidence["candidate"]["outputs"][0]["table"]
    assert table["captured_row_count"] == 3
    assert len(table["rows"]) == 1
    assert evidence["coverage"]["comparison"]["hours.csv"] == "values_match"
    assert evidence["coverage"]["column_mapping"]["hours.csv"] == {
        "team": "team",
        "mean_hours": "avg_per_event",
    }
    assert file_evidence(text, ordered=True)["coverage"]["comparison"]["hours.csv"] == "mismatch"
    named = file_evidence(text.replace("avg_per_event", "mean_hours"))
    assert named["coverage"]["comparison"]["hours.csv"] == "full_match"


@pytest.mark.parametrize(
    "text",
    [
        "team,avg\nA,2.5\nB,4\n",  # truncated
        "team,avg\nA,2.5\nB,4\nB,5\n",  # corruption outside preview
        "team,avg\nA,2.5\nB,4\nB,04\n",  # padded identifiers
        "team,avg\nA,2.5\nB,4\nB,NaN\n",
        "team,avg\nA,2.5\nB,4\nB,\n",
        "team,avg,avg\nA,2.5,1\nB,4,1\nB,4,1\n",
        "team,avg,other\nA,2.5,2.5\nB,4,4\nB,4,4\n",  # ambiguous
    ],
)
def test_csv_does_not_certify_unreliable_projections(text):
    evidence = file_evidence(text)
    assert evidence["coverage"]["comparison"]["hours.csv"] == "unverified"
    assert "column_mapping" not in evidence["coverage"]


def test_mismatch_requires_a_comparable_projection():
    for text in (
        "team,avg\nA,4\nB,2.5\nB,4\n",
        "team,avg,mean_hours\nA,2.5,0\nB,4,0\nB,4,0\n",
    ):
        evidence = file_evidence(text)
        assert evidence["coverage"]["comparison"]["hours.csv"] == "mismatch"
        assert evidence["coverage"]["differences"]["hours.csv"]["unmatched_rows"] > 0


def test_single_constant_cannot_prove_a_column_alias():
    reference = {"columns": ["sales"], "rows": [[5]], "row_count": 1, "capture": "complete"}
    other = {**reference, "columns": ["returns"]}
    assert compare_complete(reference, other, False) == "unverified"


def test_visible_outputs_keep_order_and_ignore_failed_charts():
    outputs, ids, files = delivered_outputs(
        [
            {
                "type": "tool-display_chart",
                "input": {"query_id": "query_bad"},
                "output": {"success": False},
            },
            {"type": "text", "text": '<citation-number id="query_good">1</citation-number>'},
            {
                "type": "tool-display_chart",
                "input": {"query_id": "query_good"},
                "output": {"success": True},
            },
            {"type": "text", "text": '<saved-file path="/home/exports/data.csv">data</saved-file>'},
        ]
    )
    assert [item["type"] for item in outputs] == ["text", "chart", "text", "file"]
    assert ids == ["query_good"]
    assert files == ["/home/exports/data.csv"]


@pytest.mark.parametrize("legacy", [False, True])
def test_paginated_table_checks_rows_outside_preview(legacy):
    config = {"query_id": "query_all", "chart_type": "table", "title": "All users"}
    outputs, ids, files = delivered_outputs(
        [{"type": "tool-display_chart", "input": config, "output": {"success": True}}]
    )
    assert ids == ["query_all"] and not files and outputs[0]["type"] == "table"
    if legacy:
        outputs[0]["type"] = "chart"
    rows = [[i, i * 0.125] for i in range(150)]
    ref = {
        "sql": "SELECT id, SUM(price) AS total FROM sales GROUP BY id",
        "columns": ["id", "total"],
        "rows": rows,
        "row_count": 150,
        "capture": "complete",
    }
    data = {**ref, "rows": [row[:] for row in rows]}
    candidate = {"outputs": outputs, "linked_data": {"query_all": data}}

    def evidence():
        return json.loads(
            build_judge_user_prompt(
                {"question": "Totals", "order_required": False}, "DDL", ref, candidate
            )
        )

    original = evidence()
    assert original["coverage"]["comparison"] == {"query_all": "full_match"}
    assert len(original["candidate"]["linked_data"]["query_all"]["rows"]) == 100
    data["rows"][-1] = rows[0]
    changed = evidence()
    assert original["candidate"] == changed["candidate"]
    assert changed["coverage"]["comparison"] == {"query_all": "mismatch"}
    assert changed["coverage"]["differences"]["query_all"]["unmatched_rows"] == 1
    data["rows"][-1] = rows[-1]
    data["capture"] = "unknown"
    assert evidence()["coverage"]["comparison"] == {"query_all": "incomplete"}
    candidate["linked_data"].clear()
    assert evidence()["coverage"]["comparison"] == {"query_all": "incomplete"}
    assert outputs[0]["type"] == ("chart" if legacy else "table")


def test_chart_does_not_certify_undisplayed_columns():
    chart = {"type": "chart", "result_id": "plot", "config": {"chart_type": "line"}}
    data = {"columns": ["x", "hidden"], "rows": [[1, 2]], "row_count": 1, "capture": "complete"}
    candidate = {"outputs": [chart], "linked_data": {"plot": data}}
    payload = json.loads(build_judge_user_prompt("Show both", "DDL", data, candidate))
    assert payload["coverage"]["comparison"] == {}


def test_legacy_paged_sum_with_alias_detects_replaced_last_row():
    rows = [["same name", float(i) + 0.25] for i in range(125)]
    ref = {
        "sql": "SELECT name, SUM(price) AS total FROM sales GROUP BY id, name",
        "columns": ["name", "total"],
        "rows": rows,
        "row_count": len(rows),
        "capture": "complete",
    }
    table = {
        **ref,
        "columns": ["name", "spend"],
        "rows": [[name, value + 1e-12] for name, value in reversed(rows)],
    }
    part = {"type": "chart", "result_id": "x", "config": {"chart_type": "table"}}

    def evidence():
        return json.loads(
            build_judge_user_prompt(
                {"question": "Spend by customer", "order_required": False},
                "",
                ref,
                {"outputs": [part], "linked_data": {"x": table}},
            )
        )

    before = evidence()
    assert before["coverage"]["comparison"]["x"] == "numeric_match"
    table["rows"][-1] = table["rows"][0]
    after = evidence()
    assert before["candidate"] == after["candidate"]
    assert after["coverage"]["comparison"]["x"] == "unverified"


def test_float_sum_alias_needs_exact_keys_and_whole_rows():
    gold = {
        "sql": "SELECT name, SUM(price) AS total FROM sales GROUP BY name",
        "columns": ["name", "total"],
        "rows": [["A", 1000000.1], ["A", 2.1], ["B", 3.2]],
        "row_count": 3,
        "capture": "complete",
    }
    data = {
        **gold,
        "columns": ["name", "amount"],
        "rows": [["A", 2.1], ["B", 3.2], ["A", 1000000.100001]],
    }
    mapping = {}
    assert compare_complete(gold, data, False, mapping=mapping) == "numeric_match"
    assert mapping == {"name": "name", "total": "amount"}
    assert compare_complete(gold, data, True) == "unverified"
    data["rows"][2][1] = 1000000.11
    assert compare_complete(gold, data, False) == "unverified"
    data["rows"][2][1] = 1000000.100001
    data["rows"][0][0], data["rows"][1][0] = "B", "A"
    assert compare_complete(gold, data, False) == "unverified"
    data["rows"] = [["A", 2.1], ["B", 3.2], ["A", 1000000.100001]]
    data["columns"].append("ambiguous")
    for row in data["rows"]:
        row.append(row[1])
    assert compare_complete(gold, data, False) == "unverified"


def test_matching_aggregates_preserve_integer_counts_and_keys():
    gold = {
        "sql": "SELECT team, SUM(price) AS total, SUM(units) AS quantity FROM sales GROUP BY team",
        "columns": ["team", "total", "quantity"],
        "rows": [["A", 90000000.1, 12], ["B", 70000000.2, 24]],
        "row_count": 2,
        "capture": "complete",
    }
    data = {
        **gold,
        "columns": ["team", "amount", "units"],
        "rows": [["B", 70000000.20002, 24], ["A", 90000000.1, 12]],
    }
    assert compare_complete(gold, data, False) == "numeric_match"
    data["rows"][0][2] = 25
    assert compare_complete(gold, data, False) == "unverified"


def test_incomplete_capture_is_different_from_an_unmapped_breakdown():
    ref = {"columns": ["n"], "rows": [[2]], "row_count": 1, "capture": "complete"}
    assert compare_complete(ref, {**ref, "row_count": 2}, False) == "incomplete"
    split = {**ref, "rows": [[1], [1]], "row_count": 2}
    assert compare_complete(ref, split, False) == "unverified"


def test_shared_keys_expose_an_omission_even_if_measure_aliases_do_not_align():
    ref = {
        "columns": ["team", "points"],
        "rows": [["A", 1], ["B", 3], ["C", 2]],
        "row_count": 3,
        "capture": "complete",
    }
    data = {**ref, "columns": ["team", "score"], "rows": [["A", 1], ["B", 3], ["B", 3]]}
    diff = {}
    assert compare_complete(ref, data, False, differences=diff) == "mismatch"
    assert diff == {"shared_columns": ["team"], "unmatched_rows": 1}


def test_joint_numeric_evidence_does_not_certify_entity_identity():
    ref = {
        "columns": ["name", "count", "price"],
        "rows": [["unknown", 2, 4.1], ["unknown", 5, 6.1]],
        "row_count": 2,
        "capture": "complete",
    }
    data = {
        **ref,
        "columns": ["id", "n", "amount"],
        "rows": [[11, 5, 6.100000000001], [12, 2, 4.1]],
    }

    def compare():
        payload = build_judge_user_prompt(
            {"question": "List products", "order_required": False},
            "",
            ref,
            query_candidate(data),
            maximum=1,
        )
        return json.loads(payload)["coverage"]

    assert compare()["comparison"]["query"] == "unverified"
    assert compare()["partial_values"]["query"] == {"count": "n", "price": "amount"}
    data["rows"][0][1], data["rows"][1][1] = 2, 5
    assert "partial_values" not in compare()


def test_explicit_display_rounding_does_not_relax_ranking_or_keys():
    ref = {
        "sql": "SELECT label, AVG(duration) AS mean FROM t GROUP BY label",
        "columns": ["label", "mean"],
        "rows": [["A", 2.531], ["B", 3.94]],
        "row_count": 2,
        "capture": "complete",
    }
    data = {
        **ref,
        "sql": "SELECT label, ROUND(AVG(duration), 1) AS hours FROM t GROUP BY label",
        "columns": ["label", "hours"],
        "rows": [["B", 3.9], ["A", 2.5]],
    }
    assert compare_complete(ref, data, False) == "display_match"
    named = {**data, "sql": data["sql"].replace("hours", "mean"), "columns": ["label", "mean"]}
    assert compare_complete(ref, named, False) == "display_match"
    assert compare_complete(ref, data, True) == "unverified"
    assert compare_complete(ref, {**data, "sql": ""}, False) == "unverified"
    data["rows"][1][1] = 2.6
    assert compare_complete(ref, data, False) == "unverified"


def test_concatenated_text_preserves_relationships_and_nulls():
    ref = {
        "sql": "SELECT p.first, p.last, p.role, m.first AS mf, m.last AS ml FROM people p "
        "LEFT JOIN people m ON p.parent=m.id",
        "columns": ["first", "last", "role", "mf", "ml"],
        "rows": [["A", "B", "lead", None, None], ["C", "D", "staff", "A", "B"]],
        "row_count": 2,
        "capture": "complete",
    }
    data = {
        **ref,
        "sql": "SELECT CONCAT(p.first,' ',p.last) AS person, p.role AS title, "
        "CONCAT(m.first,' ',m.last) AS boss FROM people p "
        "LEFT JOIN people m ON p.parent=m.id",
        "columns": ["person", "title", "boss"],
        "rows": [["C D", "staff", "A B"], ["A B", "lead", None]],
    }
    assert compare_complete(ref, data, False) == "display_match"
    data["rows"][0][2], data["rows"][1][2] = None, "A B"
    assert compare_complete(ref, data, False) not in ("display_match", "full_match")
    data["rows"] = [["A B", "lead", None], ["C D", "staff", None]]
    ref["rows"][1][-1] = None
    assert compare_complete(ref, data, False) == "unverified"


def test_menu_exports_are_collected_once_and_only_after_success():
    def export(path, **changes):
        return {
            "type": "tool-execute_sql",
            "state": "output-available",
            "output": {"saved_file": {"path": path}},
            **changes,
        }

    parts = [
        export("/home/detail.csv"),
        export("/home/detail.csv"),
        export("/home/inline.csv"),
        export("/home/failed.csv", state="output-error"),
        export("/home/ignored.csv", type="data-note"),
        export("/home/ignored.csv", output={"success": False, "saved_file": {"path": "bad"}}),
        {
            "type": "tool-execute_sandboxed_code",
            "state": "output-available",
            "output": {"saved_files": ["/home/temp.csv", "/home/final.parquet"]},
        },
        {"type": "text", "text": '<saved-file path="/home/inline.csv">File</saved-file>'},
    ]
    outputs, ids, paths = delivered_outputs(parts)
    assert not ids
    assert paths == ["/home/inline.csv", "/home/detail.csv", "/home/final.parquet"]
    assert [o["path"] for o in outputs if o.get("source") == "artifacts_menu"] == paths[1:]
    # A successful export can precede the final text in another assistant message.
    _, _, paths = delivered_outputs([{"type": "text", "text": "Done"}], menu_parts=parts[:1])
    assert paths == ["/home/detail.csv"]


def test_menu_export_requires_matching_size_and_origin(tmp_path, monkeypatch):
    part = {
        "type": "tool-execute_sql",
        "state": "output-available",
        "output": {"saved_file": {"path": "/home/results.csv", "size": 6}},
    }
    outputs, _, paths = delivered_outputs([part])
    monkeypatch.setenv("CAPPY_TOKEN", "test")
    app = Cappy("http://localhost:5005", "test", None)
    monkeypatch.setattr(app, "request", lambda _: io.BytesIO(b"x\n1\n"))
    message = {"role": "assistant", "parts": [part]}
    app.fetch_files(paths, outputs, [message], tmp_path)
    assert "size" in outputs[0]["error"]
    app.fetch_files(paths, outputs, [{**message, "isForked": True}], tmp_path)
    assert "No saved-file" in outputs[0]["error"]
    assert "csv" not in outputs[0]


def test_parquet_delivery_verifies_all_rows_and_keeps_binary_out_of_judge(tmp_path, monkeypatch):
    path = "/home/exports/data.parquet"
    output = {"type": "file", "path": path}
    buf = io.BytesIO()
    pq.write_table(pa.table({"n": [1, 2, 2], "extra": [1, 1, 1]}), buf, row_group_size=2)
    content = buf.getvalue()
    part = {
        "type": "tool-execute_sql",
        "state": "output-available",
        "output": {"saved_file": {"path": path, "size": len(content)}},
    }
    monkeypatch.setenv("CAPPY_TOKEN", "test")
    app = Cappy("http://localhost:5005", "test", None)
    monkeypatch.setattr(app, "request", lambda _: io.BytesIO(content))
    app.fetch_files([path], [output], [{"role": "assistant", "parts": [part]}], tmp_path)
    assert (tmp_path / "attachment-1.parquet").read_bytes() == content
    reference = {"columns": ["n"], "rows": [[1], [2], [2]], "row_count": 3, "capture": "complete"}
    candidate = {"outputs": [output]}
    prompt = build_judge_user_prompt("List", "DDL", reference, candidate, maximum=1)
    assert "parquet_base64" not in prompt
    data = json.loads(prompt)
    assert data["question"] == "List"
    assert data["coverage"]["comparison"][path] == "full_match"
    assert data["candidate"]["outputs"][0]["table"]["rows"] == [[1, 1]]
    reference["rows"][1] = [3]
    changed = json.loads(build_judge_user_prompt("List", "DDL", reference, candidate, maximum=1))
    assert changed["coverage"]["comparison"][path] == "mismatch"
    output["parquet_base64"] = "invalid!"
    invalid = json.loads(build_judge_user_prompt("List", "DDL", reference, candidate))
    assert invalid["candidate"]["outputs"][0]["error"]
    assert invalid["coverage"]["comparison"][path] == "incomplete"
