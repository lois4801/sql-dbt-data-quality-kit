from sql_dbt_data_quality_kit.schemas import (
    ColumnContract,
    PipelineRunReport,
    QualityCheckResult,
    QualitySeverity,
    TableSchemaContract,
)


def test_table_schema_contract_column_names():
    contract = TableSchemaContract(
        table_name="stg_service_events",
        columns=(
            ColumnContract("event_id", "TEXT", nullable=False, unique=True),
            ColumnContract("status", "TEXT", nullable=False, accepted_values=("open", "closed")),
        ),
        freshness_column="event_ts",
        max_staleness_hours=24.0,
    )
    assert contract.column_names() == {"event_id", "status"}


def test_pipeline_run_report_warnings_do_not_fail_run():
    ok = QualityCheckResult("not_null", "stg_a", True, QualitySeverity.ERROR, 0, "OK", "id")
    warn = QualityCheckResult("freshness", "stg_a", False, QualitySeverity.WARNING, 1, "Slightly stale", "ts")
    report = PipelineRunReport("run-1", ("stg_a",), (ok, warn), ())
    assert report.all_passed is True
    assert report.error_count == 0


def test_pipeline_run_report_errors_fail_run():
    bad = QualityCheckResult("unique", "stg_a", False, QualitySeverity.ERROR, 2, "2 duplicate keys", "id")
    report = PipelineRunReport("run-2", ("stg_a",), (bad,), ())
    assert report.all_passed is False
    assert report.error_count == 1
