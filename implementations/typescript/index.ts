// SQL/dbt Assertion Runner & Table Freshness SLA Gate — TypeScript Reference Implementation (sql-dbt-data-quality-kit)

export interface ClassificationSummary {
  precision: number;
  recall: number;
  f1: number;
  passedGate: boolean;
}

export function classificationMetrics(
  tp: number,
  fp: number,
  fn: number,
  minF1 = 0.85,
): ClassificationSummary {
  const precision = tp + fp === 0 ? 0 : tp / (tp + fp);
  const recall = tp + fn === 0 ? 0 : tp / (tp + fn);
  const f1 = precision + recall === 0 ? 0 : (2 * precision * recall) / (precision + recall);
  return { precision, recall, f1, passedGate: f1 >= minF1 };
}

export function percentile(values: readonly number[], p: number): number {
  if (values.length === 0) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const idx = Math.min(sorted.length - 1, Math.max(0, Math.ceil((p / 100) * sorted.length) - 1));
  return sorted[idx];
}

export function iqrOutlierCount(values: readonly number[]): number {
  if (values.length < 4) return 0;
  const q1 = percentile(values, 25);
  const q3 = percentile(values, 75);
  const iqr = q3 - q1;
  const low = q1 - 1.5 * iqr;
  const high = q3 + 1.5 * iqr;
  return values.filter((v) => v < low || v > high).length;
}

export function qualityGatePassed(
  f1: number,
  p95Ms: number,
  nullRate: number,
  minF1 = 0.85,
  maxP95Ms = 350.0,
  maxNullRate = 0.01,
): boolean {
  return f1 >= minF1 && p95Ms <= maxP95Ms && nullRate <= maxNullRate;
}
