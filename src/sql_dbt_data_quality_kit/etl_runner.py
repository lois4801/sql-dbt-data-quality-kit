"""SQLite ETL/ELT pipeline runner materializing raw tables, dbt staging views, and analytical marts."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Mapping, Any


DEFAULT_ACCOUNTS: list[dict[str, Any]] = [
    {"account_id": "ACC-100", "region_code": "atlantic", "tier": "enterprise", "created_at": "2026-12-01T10:00:00Z"},
    {"account_id": "ACC-200", "region_code": "ontario", "tier": "growth", "created_at": "2026-12-05T14:30:00Z"},
    {"account_id": "ACC-300", "region_code": "quebec", "tier": "starter", "created_at": "2026-12-10T09:15:00Z"},
]

DEFAULT_EVENTS: list[dict[str, Any]] = [
    {"event_id": "EVT-001", "account_id": "ACC-100", "channel": "voice", "stage": "converted", "response_minutes": 12.0, "sla_target_minutes": 60.0, "event_ts": "2026-12-31T14:00:00Z"},
    {"event_id": "EVT-002", "account_id": "ACC-100", "channel": "web", "stage": "qualified", "response_minutes": 75.0, "sla_target_minutes": 60.0, "event_ts": "2026-12-31T14:30:00Z"},
    {"event_id": "EVT-003", "account_id": "ACC-200", "channel": "voice", "stage": "converted", "response_minutes": 25.0, "sla_target_minutes": 120.0, "event_ts": "2026-12-31T15:00:00Z"},
    {"event_id": "EVT-004", "account_id": "ACC-300", "channel": "email", "stage": "inquiry", "response_minutes": 40.0, "sla_target_minutes": 240.0, "event_ts": "2026-12-31T15:20:00Z"},
]


def load_raw_tables(
    conn: sqlite3.Connection,
    accounts: Iterable[Mapping[str, Any]] = DEFAULT_ACCOUNTS,
    events: Iterable[Mapping[str, Any]] = DEFAULT_EVENTS,
) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS raw_customer_accounts (
            account_id TEXT,
            region_code TEXT,
            tier TEXT,
            created_at TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS raw_service_events (
            event_id TEXT,
            account_id TEXT,
            channel TEXT,
            stage TEXT,
            response_minutes REAL,
            sla_target_minutes REAL,
            event_ts TEXT
        )
        """
    )
    cur.execute("DELETE FROM raw_customer_accounts")
    cur.execute("DELETE FROM raw_service_events")

    cur.executemany(
        "INSERT INTO raw_customer_accounts (account_id, region_code, tier, created_at) VALUES (:account_id, :region_code, :tier, :created_at)",
        list(accounts),
    )
    cur.executemany(
        "INSERT INTO raw_service_events (event_id, account_id, channel, stage, response_minutes, sla_target_minutes, event_ts) "
        "VALUES (:event_id, :account_id, :channel, :stage, :response_minutes, :sla_target_minutes, :event_ts)",
        list(events),
    )
    conn.commit()


def materialize_dbt_models(conn: sqlite3.Connection, dbt_project_dir: Path) -> list[str]:
    """Executes staging models as VIEWs and mart models as TABLEs in dependency order."""
    models_root = dbt_project_dir / "models"
    materialized: list[str] = []

    for layer, kind in (("staging", "VIEW"), ("marts", "TABLE")):
        layer_dir = models_root / layer
        if not layer_dir.exists():
            continue
        for sql_file in sorted(layer_dir.glob("*.sql")):
            model_name = sql_file.stem
            sql_body = sql_file.read_text(encoding="utf-8").strip().rstrip(";")
            conn.execute(f"DROP VIEW IF EXISTS {model_name}")
            conn.execute(f"DROP TABLE IF EXISTS {model_name}")
            conn.execute(f"CREATE {kind} {model_name} AS {sql_body}")
            materialized.append(model_name)

    conn.commit()
    return materialized
