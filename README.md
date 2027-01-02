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
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
