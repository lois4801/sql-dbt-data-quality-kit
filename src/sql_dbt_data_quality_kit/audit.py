"""Structured NDJSON audit exporter for SQL + dbt data quality gate runs."""

from __future__ import annotations

from datetime import datetime, timezone
import json

from .schemas import PipelineRunReport


def export_run_ndjson(report: PipelineRunReport) -> str:
    ts = datetime.now(timezone.utc).isoformat()
    lines: list[str] = []
    for res in report.quality_results + report.dbt_results:
        record = {"timestamp_utc": ts, "run_id": report.run_id, **res.to_dict()}
        lines.append(json.dumps(record, sort_keys=True))
    return "\n".join(lines)
