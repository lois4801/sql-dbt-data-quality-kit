<div align="center">

<img src="assets/hero-banner.svg" alt="sql-dbt-data-quality-kit — Marble Vellum & Aegean Blue" width="1000">

<br/>

[![CI](https://github.com/lois4801/sql-dbt-data-quality-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/sql-dbt-data-quality-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-F5F7FA?style=flat-square&labelColor=0369A1)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>SQL & dbt Data Quality Contract Kit</strong> — SQLite raw-to-mart dbt materializer, schema-contract validator (not-null, unique, FK, accepted values, freshness), and NDJSON pipeline audit trails.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="sql-dbt-data-quality-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Traces raw operational tables through dbt staging views, the 6-check Data Quality Contract Gate, and clean mart tables with NDJSON audit logging.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="sql-dbt-data-quality-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Shows automated schema parsing, null/duplicate/orphan detection, freshness validation, and pass/fail gate reporting.

---

## 2. Why This Matters

Broken analytical tables silently poison executive dashboards and AI retrieval layers when dbt models promote unverified data. This zero-dependency kit parses dbt schema tests directly, executes SQLite staging and mart models, validates six core data quality contracts, and exports structured NDJSON run reports.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `quality_validator.py` | DataQualityValidator | Schema contract, not-null, uniqueness, referential integrity, accepted-values, and freshness checks |
| `dbt_parser.py / etl_runner.py` | parse_dbt_schema_tests, materialize_dbt_models, load_raw_tables | Parses dbt YAML tests and materializes staging views and mart tables locally in SQLite |
| `audit.py / cli.py` | export_run_ndjson, run_demo_pipeline, sql-dbt-quality CLI | Runs the complete ELT + contract-validation pipeline and outputs NDJSON telemetry |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
sql-dbt-quality
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **SQL/dbt Assertion Runner & Table Freshness SLA Gate** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Marble Vellum & Aegean Blue` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
