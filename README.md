<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="sql-dbt-data-quality-kit — SQL analytics, ETL/ELT runner, and dbt data quality validation" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/sql-dbt-data-quality-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/sql-dbt-data-quality-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-047857?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-0F766E?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live App](https://img.shields.io/badge/Live%20App-Locentra-047857?style=flat-square)](https://locentra.lodeeka.com)

<p>Zero-dependency Python + Structured Query Language (SQL) + data build tool (<strong>dbt</strong>) analytics engineering kit implementing <strong>Extract-Transform-Load (ETL) / Extract-Load-Transform (ELT) pipelines, 6 deterministic data quality gates, and 16 executable dbt schema tests</strong>.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** inspect the 4 scoped merged [Pull Requests](https://github.com/lois4801/sql-dbt-data-quality-kit/pulls?q=is%3Apr+is%3Amerged), verify Continuous Integration (CI) passes across Python 3.10–3.12, and open [Locentra](https://locentra.lodeeka.com) to see the live analytics layer this blueprint mirrors.

## What Is This Repository For? (Plain-English Overview)

Dashboards and Machine Learning (ML) models are only as trustworthy as the warehouse tables feeding them. A single duplicate key, orphan foreign key, or stale table refresh can silently distort executive Key Performance Indicators (KPIs).

**`sql-dbt-data-quality-kit`** proves production analytics engineering discipline with zero heavy runtime dependencies:
1. **ELT Pipeline Runner**: Loads raw operational tables and materializes `dbt_project/models/staging/` views and `dbt_project/models/marts/` analytical tables in dependency order.
2. **6 Deterministic Data Quality Gates**: Validates null/blank checks, uniqueness/duplicate detection, referential integrity across foreign keys, accepted value domains, timestamp freshness Service Level Agreements (SLAs), and schema contracts.
3. **Executable `dbt` `schema.yml` Suite**: Parses and executes all 16 `not_null`, `unique`, `relationships`, and `accepted_values` tests directly in CI.
4. **Structured Audit Logging**: Emits Newline-Delimited JSON (NDJSON) quality gate scorecards for downstream observability.

## Animated Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="SQL and dbt Data Quality Gate Workflow Process" width="850">
</div>

**Plain-English Explanation:** Raw account and service event records land in the warehouse (Step 01) and are standardized into clean staging views (`stg_customer_accounts`, `stg_service_events`) (Step 02). `DataQualityValidator` runs 6 automated quality checks including freshness, duplicate detection, and foreign-key integrity (Step 03), followed by all 16 `dbt` `schema.yml` contract tests (Step 04). Only verified data flows into the conversion and SLA breach analytical marts consumed by **Locentra** and **Trueline** (Step 05).

## Architecture & Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="Analytics Engineering and dbt Marts Architecture Data Flow" width="850">
</div>

**Plain-English Explanation:** This four-layer data flow shows how raw operational events are progressively refined: the Raw Landing Zone preserves source records, the `dbt` Staging Layer standardizes casing and computes SLA breach flags, the Quality & Contract Gate blocks malformed rows before promotion, and the Connected Lodeeka Apps layer serves clean KPIs to **Locentra** and **Trueline** with full NDJSON auditability.

> [!IMPORTANT]
> Mirrors the analytics engineering and `dbt-duckdb` testing patterns used in **Locentra** while remaining 100% standalone, zero-private-IP, and fast to verify in GitHub Actions via Python's built-in `sqlite3`.

## Quick Start

```bash
pip install -e ".[dev]"
pytest -v --tb=short
python -m sql_dbt_data_quality_kit --dbt-dir dbt_project
```

<details>
<summary><strong>Click to expand sample CLI JSON verification report</strong></summary>

```json
{
  "run_id": "demo-elt-001",
  "all_passed": true,
  "error_count": 0,
  "models_materialized": [
    "stg_customer_accounts",
    "stg_service_events",
    "mart_daily_conversion_kpis",
    "mart_sla_breach_summary"
  ],
  "dbt_results_count": 16
}
```

</details>

## Design Decisions, Tradeoffs & Known Limitations

- **Zero External Runtime Dependencies**: Uses Python's standard library `sqlite3` and a clean parser for `dbt_project/models/schema.yml` so CI runs in under 2 seconds without heavy database adapters.
- **Staging Views vs. Mart Tables**: Staging models materialize as `VIEW`s to avoid redundant storage while analytical marts materialize as `TABLE`s for fast dashboard reads.
- **Warning vs. Error Severity Separation**: `PipelineRunReport` distinguishes blocking `ERROR` failures from non-blocking `WARNING` alerts so teams can enforce strict release gates without alert fatigue.
- **Known Scope Boundary**: Targets ANSI SQL compatible with SQLite and DuckDB; warehouse-specific incremental macros (e.g., Snowflake/BigQuery partitioning) are intentionally excluded from this lightweight blueprint.

## Scoped Pull Request History

| PR | Branch | Scope |
|---|---|---|
| [#1](https://github.com/lois4801/sql-dbt-data-quality-kit/pull/1) | `feat/core-schemas` | Typed schema contracts, `QualityCheckResult`, `DbtTestSpec`, and `PipelineRunReport` + unit tests |
| [#2](https://github.com/lois4801/sql-dbt-data-quality-kit/pull/2) | `feat/core-engine` | SQLite ELT runner, 6 data quality validators, `dbt_project/` staging & mart SQL models + 16 `schema.yml` tests |
| [#3](https://github.com/lois4801/sql-dbt-data-quality-kit/pull/3) | `feat/cli-and-audit` | CLI pipeline verifier, NDJSON audit exporter, and integration tests |
| [#4](https://github.com/lois4801/sql-dbt-data-quality-kit/pull/4) | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, 2 studio-grade animated GIFs, and executive `README.md` |
