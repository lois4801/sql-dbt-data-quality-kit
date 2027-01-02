// SQL/dbt Assertion Runner & Table Freshness SLA Gate — C# / .NET 8 Reference Implementation (sql-dbt-data-quality-kit)
namespace SqlDbtDataQualityKit;

public sealed record ClassificationSummary(double Precision, double Recall, double F1, bool PassedGate);

public static class CoreEngine
{
    public static ClassificationSummary ClassificationMetrics(int tp, int fp, int fn, double minF1 = 0.85)
    {
        var p = tp + fp == 0 ? 0.0 : (double)tp / (tp + fp);
        var r = tp + fn == 0 ? 0.0 : (double)tp / (tp + fn);
        var f1 = p + r == 0 ? 0.0 : (2.0 * p * r) / (p + r);
        return new ClassificationSummary(p, r, f1, f1 >= minF1);
    }

    public static double Percentile(IReadOnlyList<double> values, double p)
    {
        if (values.Count == 0) return 0.0;
        var sorted = values.OrderBy(v => v).ToArray();
        var idx = Math.Clamp((int)Math.Ceiling((p / 100.0) * sorted.Length) - 1, 0, sorted.Length - 1);
        return sorted[idx];
    }

    public static int IqrOutlierCount(IReadOnlyList<double> values)
    {
        if (values.Count < 4) return 0;
        var q1 = Percentile(values, 25);
        var q3 = Percentile(values, 75);
        var iqr = q3 - q1;
        return values.Count(v => v < q1 - 1.5 * iqr || v > q3 + 1.5 * iqr);
    }

    public static bool QualityGatePassed(double f1, double p95Ms, double nullRate, double minF1 = 0.85, double maxP95 = 350.0, double maxNull = 0.01) =>
        f1 >= minF1 && p95Ms <= maxP95 && nullRate <= maxNull;
}
