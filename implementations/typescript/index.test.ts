import test from "node:test";
import assert from "node:assert/strict";
import { classificationMetrics, percentile, iqrOutlierCount, qualityGatePassed } from "./index.ts";

test("classification metrics compute exact precision, recall and F1", () => {
  const m = classificationMetrics(18, 2, 2, 0.85);
  assert.ok(Math.abs(m.precision - 0.9) < 1e-9);
  assert.ok(Math.abs(m.recall - 0.9) < 1e-9);
  assert.ok(Math.abs(m.f1 - 0.9) < 1e-9);
  assert.equal(m.passedGate, true);
});

test("percentile computes p50 and p95 accurately", () => {
  const samples = [10, 20, 30, 40, 50, 60, 70, 80, 90, 200];
  assert.equal(percentile(samples, 50), 50);
  assert.equal(percentile(samples, 95), 200);
});

test("IQR outlier detector flags extreme anomalies", () => {
  assert.equal(iqrOutlierCount([10, 11, 12, 13, 14, 15, 16, 95]), 1);
});

test("quality gate fails on high latency or null rate", () => {
  assert.equal(qualityGatePassed(0.92, 120, 0.005, 0.85, 200, 0.02), true);
  assert.equal(qualityGatePassed(0.92, 250, 0.005, 0.85, 200, 0.02), false);
  assert.equal(qualityGatePassed(0.92, 120, 0.08, 0.85, 200, 0.02), false);
});
