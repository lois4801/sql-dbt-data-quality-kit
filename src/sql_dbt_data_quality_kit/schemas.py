"""Typed schemas for ETL/ELT pipelines, data quality gates, and dbt schema contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class QualitySeverity(str, Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class ColumnContract:
    name: str
    sql_type: str
    nullable: bool = True
    unique: bool = False
    accepted_values: tuple[str, ...] = ()


@dataclass(frozen=True)
class TableSchemaContract:
    table_name: str
    columns: tuple[ColumnContract, ...]
    freshness_column: str | None = None
    max_staleness_hours: float | None = None

    def column_names(self) -> set[str]:
        return {c.name for c in self.columns}


@dataclass(frozen=True)
class QualityCheckResult:
    check_name: str
    table_name: str
    passed: bool
    severity: QualitySeverity
    failed_row_count: int
    details: str
    column_name: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "check_name": self.check_name,
            "table_name": self.table_name,
            "column_name": self.column_name,
            "passed": self.passed,
            "severity": self.severity.value,
            "failed_row_count": self.failed_row_count,
            "details": self.details,
        }


@dataclass(frozen=True)
class DbtTestSpec:
    model_name: str
    column_name: str
    test_type: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PipelineRunReport:
    run_id: str
    models_materialized: tuple[str, ...]
    quality_results: tuple[QualityCheckResult, ...]
    dbt_results: tuple[QualityCheckResult, ...]

    @property
    def all_passed(self) -> bool:
        combined = self.quality_results + self.dbt_results
        return all(r.passed or r.severity == QualitySeverity.WARNING for r in combined)

    @property
    def error_count(self) -> int:
        combined = self.quality_results + self.dbt_results
        return sum(1 for r in combined if not r.passed and r.severity == QualitySeverity.ERROR)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "all_passed": self.all_passed,
            "error_count": self.error_count,
            "models_materialized": list(self.models_materialized),
            "quality_results": [r.to_dict() for r in self.quality_results],
            "dbt_results": [r.to_dict() for r in self.dbt_results],
        }
