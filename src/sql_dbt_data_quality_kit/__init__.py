"""Zero-dependency Python + SQL + dbt analytics engineering and data quality kit."""

from .dbt_parser import execute_dbt_schema_tests, parse_dbt_schema_tests
from .etl_runner import load_raw_tables, materialize_dbt_models
from .quality_validator import DataQualityValidator
from .schemas import ColumnContract, PipelineRunReport, QualityCheckResult, QualitySeverity, TableSchemaContract

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "ColumnContract",
    "DataQualityValidator",
    "PipelineRunReport",
    "QualityCheckResult",
    "QualitySeverity",
    "TableSchemaContract",
    "execute_dbt_schema_tests",
    "load_raw_tables",
    "materialize_dbt_models",
    "parse_dbt_schema_tests",
]
