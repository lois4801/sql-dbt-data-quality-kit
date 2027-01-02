using Xunit;

namespace SqlDbtDataQualityKit;

public sealed class CoreEngineTests
{
    [Fact]
    public void ComputesClassificationF1()
    {
        var m = CoreEngine.ClassificationMetrics(18, 2, 2, 0.85);
        Assert.Equal(0.9, m.F1, 6);
        Assert.True(m.PassedGate);
    }

    [Fact]
    public void ComputesPercentiles()
    {
        var s = new double[] { 10, 20, 30, 40, 50, 60, 70, 80, 90, 200 };
        Assert.Equal(50.0, CoreEngine.Percentile(s, 50));
        Assert.Equal(200.0, CoreEngine.Percentile(s, 95));
    }

    [Fact]
    public void DetectsIqrOutliers()
    {
        Assert.Equal(1, CoreEngine.IqrOutlierCount(new double[] { 10, 11, 12, 13, 14, 15, 16, 95 }));
    }

    [Fact]
    public void EnforcesQualityGate()
    {
        Assert.True(CoreEngine.QualityGatePassed(0.92, 120, 0.005, 0.85, 200, 0.02));
        Assert.False(CoreEngine.QualityGatePassed(0.92, 250, 0.005, 0.85, 200, 0.02));
    }
}
