from scripts.report_run import discover_systems, load_meta, mean_label, report_labels


def test_missing_usage_is_distinct_from_zero():
    assert mean_label([None, None], "ms") == "N/A"
    assert mean_label([None, 0, 10], "ms") == "5ms"
    assert mean_label([0]) == "0"


def test_runner_manifest_is_not_a_question_artifact(tmp_path):
    arm = tmp_path / "test-run" / "cappy"
    arm.mkdir(parents=True)
    (arm / "q801.json").write_text('{"tokens_in": 42}')
    (arm / "input.manifest.json").write_text('{"model": "deepseek-flash"}')
    assert load_meta(tmp_path, "test-run", "cappy", "tokens_in") == {801: 42}


def test_icl_report_order_and_profile_label(tmp_path):
    root = tmp_path / "test-run"
    profiles = ["cappy_schema_only", "cappy_semantic", "cappy_question_sql_pairs"]
    for profile in reversed(profiles):
        directory = root / "scoring" / profile
        directory.mkdir(parents=True)
        (directory / "q101.json").write_text("{}")
    assert discover_systems(tmp_path, "test-run") == profiles
    (root / "experiment.json").write_text('{"context":"cappy_question_sql_pairs"}')
    assert report_labels(tmp_path, "test-run", ["cappy"]) == {"cappy": profiles[-1]}
