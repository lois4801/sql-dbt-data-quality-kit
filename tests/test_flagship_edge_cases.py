import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import pytest

from sql_dbt_data_quality_kit.audit import export_run_ndjson
from sql_dbt_data_quality_kit.cli import main as cli_main, run_demo_pipeline
from sql_dbt_data_quality_kit.quality_validator import DataQualityValidator
from sql_dbt_data_quality_kit.schemas import ColumnContract, TableSchemaContract


def _conn():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE accounts (account_id TEXT PRIMARY KEY, tier TEXT)")
    c.execute("CREATE TABLE events (event_id TEXT, account_id TEXT, status TEXT, created_at TEXT)")
    c.executemany("INSERT INTO accounts VALUES (?, ?)", [("a1", "enterprise"), ("a2", "growth")])
    c.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", [
        ("e1", "a1", "ok", "2027-01-01T11:30:00+00:00"),
        ("e2", "a2", "ok", "2027-01-01T11:45:00+00:00"),
    ])
    return c


def test_check_not_null_passes_and_catches_null():
    c = _conn()
    v = DataQualityValidator(c)
    assert v.check_not_null("events", "event_id").passed is True
    c.execute("INSERT INTO events VALUES (NULL, 'a1', 'ok', '2027-01-01T11:50:00+00:00')")
    assert v.check_not_null("events", "event_id").passed is False


def test_check_unique_passes_and_catches_duplicate():
    c = _conn()
    v = DataQualityValidator(c)
    assert v.check_unique("events", "event_id").passed is True
    c.execute("INSERT INTO events VALUES ('e1', 'a1', 'ok', '2027-01-01T11:50:00+00:00')")
    assert v.check_unique("events", "event_id").passed is False


def test_check_referential_integrity_passes_and_catches_orphan():
    c = _conn()
    v = DataQualityValidator(c)
    assert v.check_referential_integrity("events", "account_id", "accounts", "account_id").passed is True
    c.execute("INSERT INTO events VALUES ('e3', 'orphan', 'ok', '2027-01-01T11:55:00+00:00')")
    assert v.check_referential_integrity("events", "account_id", "accounts", "account_id").passed is False


def test_check_accepted_values_passes_and_catches_invalid():
    c = _conn()
    v = DataQualityValidator(c)
    assert v.check_accepted_values("events", "status", ["ok", "warn"]).passed is True
    c.execute("INSERT INTO events VALUES ('e4', 'a1', 'corrupted', '2027-01-01T11:55:00+00:00')")
    assert v.check_accepted_values("events", "status", ["ok", "warn"]).passed is False


def test_check_freshness_passes_and_catches_stale():
    c = _conn()
    v = DataQualityValidator(c)
    ref = datetime(2027, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    assert v.check_freshness("events", "created_at", max_staleness_hours=2.0, reference_utc=ref).passed is True
    far_future = datetime(2027, 1, 5, 12, 0, 0, tzinfo=timezone.utc)
    assert v.check_freshness("events", "created_at", max_staleness_hours=2.0, reference_utc=far_future).passed is False


def test_validate_schema_contract_passes_for_matching_columns():
    c = _conn()
    v = DataQualityValidator(c)
    contract = TableSchemaContract(
        table_name="accounts",
        columns=(ColumnContract("account_id", "TEXT", nullable=False, unique=True), ColumnContract("tier", "TEXT")),
    )
    res = v.validate_schema_contract(contract)
    assert all(r.passed for r in res)


def test_validate_schema_contract_fails_on_missing_column():
    c = _conn()
    v = DataQualityValidator(c)
    contract = TableSchemaContract(
        table_name="accounts",
        columns=(ColumnContract("account_id", "TEXT"), ColumnContract("missing_col", "TEXT")),
    )
    res = v.validate_schema_contract(contract)
    assert any(not r.passed for r in res)


def test_demo_pipeline_and_ndjson_export():
    dbt_dir = Path(__file__).resolve().parents[1] / "dbt_project"
    rep = run_demo_pipeline(dbt_dir, reference_utc=datetime(2027, 1, 1, 12, 0, 0, tzinfo=timezone.utc))
    assert rep.all_passed is True
    ndjson = export_run_ndjson(rep)
    assert len(ndjson.strip().splitlines()) >= 1


def test_table_schema_contract_column_names():
    contract = TableSchemaContract(table_name="t", columns=(ColumnContract("a", "INT"), ColumnContract("b", "TEXT")))
    # Column names are an unordered set; Python randomizes string hashes per process.
    assert contract.column_names() == {"a", "b"}


def test_cli_main_runs_cleanly(capsys):
    rc = cli_main([])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0
