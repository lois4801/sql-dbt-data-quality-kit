from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from sql_dbt_data_quality_kit.dbt_parser import execute_dbt_schema_tests, parse_dbt_schema_tests
from sql_dbt_data_quality_kit.etl_runner import DEFAULT_ACCOUNTS, DEFAULT_EVENTS, load_raw_tables, materialize_dbt_models
from sql_dbt_data_quality_kit.quality_validator import DataQualityValidator
from sql_dbt_data_quality_kit.schemas import ColumnContract, TableSchemaContract

DBT_DIR = Path(__file__).resolve().parents[1] / "dbt_project"


def test_etl_and_dbt_models_materialize_and_pass_all_16_schema_tests():
    conn = sqlite3.connect(":memory:")
    load_raw_tables(conn)
    models = materialize_dbt_models(conn, DBT_DIR)

    assert "stg_customer_accounts" in models
    assert "stg_service_events" in models
    assert "mart_daily_conversion_kpis" in models
    assert "mart_sla_breach_summary" in models

    specs = parse_dbt_schema_tests(DBT_DIR / "models" / "schema.yml")
    assert len(specs) == 16

    results = execute_dbt_schema_tests(conn, DBT_DIR / "models" / "schema.yml")
    assert len(results) == 16
    assert all(r.passed for r in results)

    # Verify mart KPI math
    row = conn.execute("SELECT conversion_rate_pct FROM mart_daily_conversion_kpis WHERE region_code = 'ATLANTIC' AND channel = 'voice'").fetchone()
    assert row[0] == 100.0


def test_quality_validator_detects_duplicates_orphans_and_staleness():
    conn = sqlite3.connect(":memory:")
    bad_events = list(DEFAULT_EVENTS) + [
        {
            "event_id": "EVT-001",  # duplicate
            "account_id": "ACC-MISSING",  # orphan FK
            "channel": "fax",  # invalid accepted_value
            "stage": "inquiry",
            "response_minutes": 10.0,
            "sla_target_minutes": 60.0,
            "event_ts": "2026-12-01T00:00:00Z",
        }
    ]
    load_raw_tables(conn, DEFAULT_ACCOUNTS, bad_events)
    materialize_dbt_models(conn, DBT_DIR)
    validator = DataQualityValidator(conn)

    dup = validator.check_unique("stg_service_events", "event_id")
    orphan = validator.check_referential_integrity("stg_service_events", "account_id", "stg_customer_accounts", "account_id")
    domain = validator.check_accepted_values("stg_service_events", "channel", ("voice", "web", "email"))
    fresh_ok = validator.check_freshness(
        "stg_service_events",
        "event_ts",
        max_staleness_hours=6.0,
        reference_utc=datetime(2026, 12, 31, 18, 0, tzinfo=timezone.utc),
    )
    fresh_stale = validator.check_freshness(
        "stg_service_events",
        "event_ts",
        max_staleness_hours=1.0,
        reference_utc=datetime(2027, 1, 2, 0, 0, tzinfo=timezone.utc),
    )

    assert dup.passed is False and dup.failed_row_count == 1
    assert orphan.passed is False and orphan.failed_row_count == 1
    assert domain.passed is False and domain.failed_row_count == 1
    assert fresh_ok.passed is True
    assert fresh_stale.passed is False


def test_schema_contract_catches_missing_column():
    conn = sqlite3.connect(":memory:")
    load_raw_tables(conn)
    materialize_dbt_models(conn, DBT_DIR)
    validator = DataQualityValidator(conn)

    contract = TableSchemaContract(
        table_name="mart_sla_breach_summary",
        columns=(
            ColumnContract("tier", "TEXT", nullable=False, unique=True),
            ColumnContract("ticket_count", "INT", nullable=False),
            ColumnContract("breach_count", "INT", nullable=False),
            ColumnContract("breach_rate_pct", "REAL", nullable=False),
            ColumnContract("missing_col", "TEXT", nullable=True),
        ),
    )
    results = validator.validate_schema_contract(contract)
    assert results[0].check_name == "schema_contract"
    assert results[0].passed is False


def test_not_null_check_catches_blank_and_null_strings():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id TEXT)")
    conn.executemany("INSERT INTO t VALUES (?)", [("ok",), ("",), (None,)])
    validator = DataQualityValidator(conn)
    res = validator.check_not_null("t", "id")
    assert res.passed is False
    assert res.failed_row_count == 2


def test_mart_sla_breach_summary_calculates_exact_breach_rate():
    conn = sqlite3.connect(":memory:")
    load_raw_tables(conn)
    materialize_dbt_models(conn, DBT_DIR)
    row = conn.execute("SELECT ticket_count, breach_count, breach_rate_pct FROM mart_sla_breach_summary WHERE tier = 'enterprise'").fetchone()
    assert row == (2, 1, 50.0)
