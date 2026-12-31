"""Deterministic SQL data quality validator covering 6 production gates."""

from __future__ import annotations

from datetime import datetime, timezone
import sqlite3

from .schemas import QualityCheckResult, QualitySeverity, TableSchemaContract


def _parse_iso_utc(ts: str) -> datetime:
    cleaned = ts.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


class DataQualityValidator:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def validate_schema_contract(self, contract: TableSchemaContract) -> list[QualityCheckResult]:
        results: list[QualityCheckResult] = []
        actual_cols = {
            row[1] for row in self.conn.execute(f"PRAGMA table_info({contract.table_name})").fetchall()
        }
        expected_cols = contract.column_names()
        missing = sorted(expected_cols - actual_cols)
        extra = sorted(actual_cols - expected_cols)

        results.append(
            QualityCheckResult(
                check_name="schema_contract",
                table_name=contract.table_name,
                passed=len(missing) == 0 and len(extra) == 0,
                severity=QualitySeverity.ERROR,
                failed_row_count=len(missing) + len(extra),
                details="Schema matches contract." if not missing and not extra else f"Missing={missing}, Extra={extra}",
            )
        )

        for col in contract.columns:
            if col.name not in actual_cols:
                continue
            if not col.nullable:
                results.append(self.check_not_null(contract.table_name, col.name))
            if col.unique:
                results.append(self.check_unique(contract.table_name, col.name))
            if col.accepted_values:
                results.append(self.check_accepted_values(contract.table_name, col.name, col.accepted_values))

        return results

    def check_not_null(self, table_name: str, column_name: str) -> QualityCheckResult:
        count = self.conn.execute(
            f"SELECT COUNT(*) FROM {table_name} WHERE {column_name} IS NULL OR TRIM(CAST({column_name} AS TEXT)) = ''"
        ).fetchone()[0]
        return QualityCheckResult(
            check_name="not_null",
            table_name=table_name,
            column_name=column_name,
            passed=count == 0,
            severity=QualitySeverity.ERROR,
            failed_row_count=int(count),
            details="No null or blank values." if count == 0 else f"Found {count} null/blank values.",
        )

    def check_unique(self, table_name: str, column_name: str) -> QualityCheckResult:
        count = self.conn.execute(
            f"SELECT COUNT(*) FROM (SELECT {column_name} FROM {table_name} GROUP BY {column_name} HAVING COUNT(*) > 1)"
        ).fetchone()[0]
        return QualityCheckResult(
            check_name="unique",
            table_name=table_name,
            column_name=column_name,
            passed=count == 0,
            severity=QualitySeverity.ERROR,
            failed_row_count=int(count),
            details="All values unique." if count == 0 else f"Found {count} duplicate key groups.",
        )

    def check_referential_integrity(
        self,
        child_table: str,
        child_column: str,
        parent_table: str,
        parent_column: str,
    ) -> QualityCheckResult:
        count = self.conn.execute(
            f"""
            SELECT COUNT(*) FROM {child_table} c
            LEFT JOIN {parent_table} p ON c.{child_column} = p.{parent_column}
            WHERE c.{child_column} IS NOT NULL AND p.{parent_column} IS NULL
            """
        ).fetchone()[0]
        return QualityCheckResult(
            check_name="referential_integrity",
            table_name=child_table,
            column_name=child_column,
            passed=count == 0,
            severity=QualitySeverity.ERROR,
            failed_row_count=int(count),
            details=(
                f"All keys match {parent_table}.{parent_column}."
                if count == 0
                else f"Found {count} orphan keys missing from {parent_table}.{parent_column}."
            ),
        )

    def check_accepted_values(
        self, table_name: str, column_name: str, accepted_values: tuple[str, ...] | list[str]
    ) -> QualityCheckResult:
        placeholders = ",".join("?" for _ in accepted_values)
        count = self.conn.execute(
            f"SELECT COUNT(*) FROM {table_name} WHERE {column_name} IS NOT NULL AND {column_name} NOT IN ({placeholders})",
            tuple(accepted_values),
        ).fetchone()[0]
        return QualityCheckResult(
            check_name="accepted_values",
            table_name=table_name,
            column_name=column_name,
            passed=count == 0,
            severity=QualitySeverity.ERROR,
            failed_row_count=int(count),
            details="All values within allowed domain." if count == 0 else f"Found {count} out-of-domain values.",
        )

    def check_freshness(
        self,
        table_name: str,
        timestamp_column: str,
        max_staleness_hours: float,
        reference_utc: datetime | None = None,
    ) -> QualityCheckResult:
        ref = reference_utc or datetime.now(timezone.utc)
        row = self.conn.execute(f"SELECT MAX({timestamp_column}) FROM {table_name}").fetchone()
        max_ts = row[0] if row else None
        if not max_ts:
            return QualityCheckResult(
                check_name="freshness",
                table_name=table_name,
                column_name=timestamp_column,
                passed=False,
                severity=QualitySeverity.ERROR,
                failed_row_count=1,
                details="Table has no timestamp values.",
            )
        age_hours = (ref - _parse_iso_utc(str(max_ts))).total_seconds() / 3600.0
        passed = age_hours <= max_staleness_hours
        return QualityCheckResult(
            check_name="freshness",
            table_name=table_name,
            column_name=timestamp_column,
            passed=passed,
            severity=QualitySeverity.ERROR,
            failed_row_count=0 if passed else 1,
            details=f"Latest record age is {age_hours:.2f}h (limit {max_staleness_hours:.2f}h).",
        )
