-- SQL/dbt Assertion Runner & Table Freshness SLA Gate — SQLite Schema & Synthetic Eval Seed (sql-dbt-data-quality-kit)
CREATE TABLE IF NOT EXISTS dbt_quality_assertions (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dbt_model_name TEXT NOT NULL,
    f1_score REAL NOT NULL,
    p95_latency_ms REAL NOT NULL,
    null_rate REAL NOT NULL,
    gate_passed INTEGER NOT NULL CHECK (gate_passed IN (0, 1)),
    evaluated_at TEXT NOT NULL
);

INSERT INTO dbt_quality_assertions (dbt_model_name, f1_score, p95_latency_ms, null_rate, gate_passed, evaluated_at) VALUES
('suite-core-v1', 0.91, 118.5, 0.004, 1, '2027-01-01T13:00:00Z'),
('suite-edge-v1', 0.88, 165.0, 0.008, 1, '2027-01-01T13:05:00Z'),
('suite-stress-v1', 0.74, 340.2, 0.060, 0, '2027-01-01T13:10:00Z');
