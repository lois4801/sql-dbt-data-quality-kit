"""Command-line runner for executing the SQL + dbt pipeline and data quality gates."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys

from .audit import export_run_ndjson
from .dbt_parser import execute_dbt_schema_tests
from .etl_runner import load_raw_tables, materialize_dbt_models
from .quality_validator import DataQualityValidator
from .schemas import PipelineRunReport


def run_demo_pipeline(dbt_project_dir: Path, reference_utc: datetime | None = None) -> PipelineRunReport:
    conn = sqlite3.connect(":memory:")
    load_raw_tables(conn)
    models = materialize_dbt_models(conn, dbt_project_dir)

    validator = DataQualityValidator(conn)
    quality_results = [
        validator.check_freshness(
            "stg_service_events",
            "event_ts",
            max_staleness_hours=24.0,
            reference_utc=reference_utc or datetime(2026, 12, 31, 18, 0, tzinfo=timezone.utc),
        )
    ]
    dbt_results = execute_dbt_schema_tests(conn, dbt_project_dir / "models" / "schema.yml")

    return PipelineRunReport(
        run_id="demo-elt-001",
        models_materialized=tuple(models),
        quality_results=tuple(quality_results),
        dbt_results=tuple(dbt_results),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run SQL + dbt analytics engineering quality gates.")
    parser.add_argument("--dbt-dir", type=Path, default=Path("dbt_project"), help="Path to dbt_project directory")
    parser.add_argument("--ndjson", action="store_true", help="Emit NDJSON audit lines instead of JSON summary")
    args = parser.parse_args(argv)

    report = run_demo_pipeline(args.dbt_dir)
    if args.ndjson:
        print(export_run_ndjson(report))
    else:
        print(json.dumps(report.to_dict(), indent=2))
    return 0 if report.all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
