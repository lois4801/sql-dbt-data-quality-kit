// SQL/dbt Assertion Runner & Table Freshness SLA Gate — Java 21 Reference Implementation (sql-dbt-data-quality-kit)
import java.util.*;

public final class CoreEngine {
    public record ClassificationSummary(double precision, double recall, double f1, boolean passedGate) {}

    public static ClassificationSummary classificationMetrics(int tp, int fp, int fn, double minF1) {
        double p = (tp + fp) == 0 ? 0.0 : (double) tp / (tp + fp);
        double r = (tp + fn) == 0 ? 0.0 : (double) tp / (tp + fn);
        double f1 = (p + r) == 0 ? 0.0 : (2.0 * p * r) / (p + r);
        return new ClassificationSummary(p, r, f1, f1 >= minF1);
    }

    public static double percentile(double[] values, double p) {
        if (values.length == 0) return 0.0;
        double[] cp = Arrays.copyOf(values, values.length);
        Arrays.sort(cp);
        int idx = (int) Math.ceil((p / 100.0) * cp.length) - 1;
        idx = Math.max(0, Math.min(cp.length - 1, idx));
        return cp[idx];
    }

    public static int iqrOutlierCount(double[] values) {
        if (values.length < 4) return 0;
        double q1 = percentile(values, 25);
        double q3 = percentile(values, 75);
        double iqr = q3 - q1;
        double low = q1 - 1.5 * iqr, high = q3 + 1.5 * iqr;
        int c = 0;
        for (double v : values) if (v < low || v > high) c++;
        return c;
    }

    public static boolean qualityGatePassed(double f1, double p95Ms, double nullRate, double minF1, double maxP95, double maxNull) {
        return f1 >= minF1 && p95Ms <= maxP95 && nullRate <= maxNull;
    }
}
