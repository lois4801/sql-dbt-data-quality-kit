import json
from pathlib import Path

from sql_dbt_data_quality_kit.audit import export_run_ndjson
from sql_dbt_data_quality_kit.cli import main, run_demo_pipeline

DBT_DIR = Path(__file__).resolve().parents[1] / "dbt_project"


def test_cli_json_summary_exits_zero(capsys):
    exit_code = main(["--dbt-dir", str(DBT_DIR)])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert payload["all_passed"] is True
    assert payload["error_count"] == 0
    assert len(payload["dbt_results"]) == 16


def test_ndjson_audit_export_produces_valid_lines():
    report = run_demo_pipeline(DBT_DIR)
    ndjson = export_run_ndjson(report)
    lines = [json.loads(line) for line in ndjson.splitlines() if line.strip()]
    assert len(lines) == 17
    assert all(item["passed"] is True for item in lines)


def test_cli_ndjson_flag_emits_17_lines(capsys):
    exit_code = main(["--dbt-dir", str(DBT_DIR), "--ndjson"])
    captured = capsys.readouterr()
    lines = [json.loads(line) for line in captured.out.splitlines() if line.strip()]
    assert exit_code == 0
    assert len(lines) == 17
