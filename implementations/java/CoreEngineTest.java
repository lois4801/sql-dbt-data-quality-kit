public final class CoreEngineTest {
    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        var m = CoreEngine.classificationMetrics(18, 2, 2, 0.85);
        check(Math.abs(m.f1() - 0.9) < 1e-9 && m.passedGate(), "F1 metric failed");
        double[] s = {10, 20, 30, 40, 50, 60, 70, 80, 90, 200};
        check(CoreEngine.percentile(s, 50) == 50.0 && CoreEngine.percentile(s, 95) == 200.0, "percentile failed");
        check(CoreEngine.iqrOutlierCount(new double[]{10, 11, 12, 13, 14, 15, 16, 95}) == 1, "IQR outlier failed");
        check(CoreEngine.qualityGatePassed(0.92, 120, 0.005, 0.85, 200, 0.02) && !CoreEngine.qualityGatePassed(0.92, 250, 0.005, 0.85, 200, 0.02), "gate failed");
        System.out.println("Java CoreEngineTest passed (4/4)");
    }
}
