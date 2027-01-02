/* SQL/dbt Assertion Runner & Table Freshness SLA Gate — C11 Reference Implementation (sql-dbt-data-quality-kit) */
#include <math.h>
#include <stddef.h>
#include <stdlib.h>

double compute_f1(int tp, int fp, int fn) {
    double p = (tp + fp) == 0 ? 0.0 : (double)tp / (double)(tp + fp);
    double r = (tp + fn) == 0 ? 0.0 : (double)tp / (double)(tp + fn);
    return (p + r) == 0.0 ? 0.0 : (2.0 * p * r) / (p + r);
}

static int cmp_double(const void *a, const void *b) {
    double da = *(const double *)a, db = *(const double *)b;
    return (da > db) - (da < db);
}

double compute_percentile(const double *values, size_t n, double p) {
    if (n == 0) return 0.0;
    double *cp = (double *)malloc(n * sizeof(double));
    if (!cp) return 0.0;
    for (size_t i = 0; i < n; i++) cp[i] = values[i];
    qsort(cp, n, sizeof(double), cmp_double);
    int idx = (int)ceil((p / 100.0) * (double)n) - 1;
    if (idx < 0) idx = 0;
    if ((size_t)idx >= n) idx = (int)n - 1;
    double out = cp[idx];
    free(cp);
    return out;
}

int quality_gate_passed(double f1, double p95_ms, double null_rate, double min_f1, double max_p95, double max_null) {
    return (f1 >= min_f1 && p95_ms <= max_p95 && null_rate <= max_null) ? 1 : 0;
}
