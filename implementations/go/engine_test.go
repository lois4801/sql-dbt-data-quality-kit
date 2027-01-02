package sqldbtquality

import (
	"math"
	"testing"
)

func TestClassificationMetrics(t *testing.T) {
	m := ClassificationMetrics(18, 2, 2, 0.85)
	if math.Abs(m.F1-0.9) > 1e-9 || !m.PassedGate {
		t.Fatalf("unexpected metrics: %+v", m)
	}
}

func TestPercentile(t *testing.T) {
	s := []float64{10, 20, 30, 40, 50, 60, 70, 80, 90, 200}
	if Percentile(s, 50) != 50 || Percentile(s, 95) != 200 {
		t.Fatal("percentile mismatch")
	}
}

func TestIQROutlierCount(t *testing.T) {
	if IQROutlierCount([]float64{10, 11, 12, 13, 14, 15, 16, 95}) != 1 {
		t.Fatal("expected 1 IQR outlier")
	}
}

func TestQualityGate(t *testing.T) {
	if !QualityGatePassed(0.92, 120, 0.005, 0.85, 200, 0.02) {
		t.Fatal("expected quality gate to pass")
	}
	if QualityGatePassed(0.92, 250, 0.005, 0.85, 200, 0.02) {
		t.Fatal("expected quality gate to fail on p95")
	}
}
