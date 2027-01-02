#include <assert.h>
#include <math.h>
#include <stddef.h>
#include <stdio.h>

double compute_f1(int tp, int fp, int fn);
double compute_percentile(const double *values, size_t n, double p);
int quality_gate_passed(double f1, double p95_ms, double null_rate, double min_f1, double max_p95, double max_null);

int main(void) {
    assert(fabs(compute_f1(18, 2, 2) - 0.9) < 1e-9);
    double s[10] = {10, 20, 30, 40, 50, 60, 70, 80, 90, 200};
    assert(compute_percentile(s, 10, 50.0) == 50.0);
    assert(compute_percentile(s, 10, 95.0) == 200.0);
    assert(quality_gate_passed(0.92, 120.0, 0.005, 0.85, 200.0, 0.02) == 1);
    assert(quality_gate_passed(0.92, 250.0, 0.005, 0.85, 200.0, 0.02) == 0);
    printf("C11 test_core passed (4/4)\n");
    return 0;
}
