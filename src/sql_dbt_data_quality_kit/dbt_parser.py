"""Zero-dependency dbt schema.yml parser and test executor."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3

from .quality_validator import DataQualityValidator
from .schemas import DbtTestSpec, QualityCheckResult


def parse_dbt_schema_tests(schema_yml_path: Path) -> list[DbtTestSpec]:
    """Parses standard dbt v2 models/schema.yml test definitions without external YAML deps."""
    lines = schema_yml_path.read_text(encoding="utf-8").splitlines()
    specs: list[DbtTestSpec] = []

    current_model: str | None = None
    current_col: str | None = None
    pending_test: str | None = None
    pending_params: dict[str, object] = {}

    def flush_pending() -> None:
        nonlocal pending_test, pending_params
        if pending_test and current_model and current_col:
            specs.append(DbtTestSpec(current_model, current_col, pending_test, dict(pending_params)))
        pending_test = None
        pending_params = {}

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))

        if indent == 2 and stripped.startswith("- name:"):
            flush_pending()
            current_model = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            current_col = None
        elif indent == 6 and stripped.startswith("- name:"):
            flush_pending()
            current_col = stripped.split(":", 1)[1].strip().strip('"').strip("'")
        elif indent == 10 and stripped.startswith("- "):
            flush_pending()
            item = stripped[2:].strip()
            if item.endswith(":"):
                pending_test = item[:-1].strip()
                pending_params = {}
            else:
                if current_model and current_col:
                    specs.append(DbtTestSpec(current_model, current_col, item, {}))
        elif indent >= 14 and pending_test and ":" in stripped:
            k, v = stripped.split(":", 1)
            key = k.strip()
            val_raw = v.strip()
            if val_raw.startswith("[") and val_raw.endswith("]"):
                pending_params[key] = json.loads(val_raw)
            else:
                pending_params[key] = val_raw.strip('"').strip("'")

    flush_pending()
    return specs


def execute_dbt_schema_tests(conn: sqlite3.Connection, schema_yml_path: Path) -> list[QualityCheckResult]:
    validator = DataQualityValidator(conn)
    specs = parse_dbt_schema_tests(schema_yml_path)
    results: list[QualityCheckResult] = []

    for spec in specs:
        if spec.test_type == "not_null":
            results.append(validator.check_not_null(spec.model_name, spec.column_name))
        elif spec.test_type == "unique":
            results.append(validator.check_unique(spec.model_name, spec.column_name))
        elif spec.test_type == "accepted_values":
            values = spec.params.get("values", [])
            results.append(validator.check_accepted_values(spec.model_name, spec.column_name, list(values)))
        elif spec.test_type == "relationships":
            target_table = str(spec.params["to"])
            target_field = str(spec.params["field"])
            results.append(
                validator.check_referential_integrity(spec.model_name, spec.column_name, target_table, target_field)
            )
    return results
