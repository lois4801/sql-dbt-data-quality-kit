// Package sqldbtquality provides the Go implementation of SQL/dbt Assertion Runner & Table Freshness SLA Gate.
package sqldbtquality

import (
	"math"
	"sort"
)

type ClassificationSummary struct {
	Precision  float64
	Recall     float64
	F1         float64
	PassedGate bool
}

func ClassificationMetrics(tp, fp, fn int, minF1 float64) ClassificationSummary {
	var prec, rec, f1 float64
	if tp+fp > 0 {
		prec = float64(tp) / float64(tp+fp)
	}
	if tp+fn > 0 {
		rec = float64(tp) / float64(tp+fn)
	}
	if prec+rec > 0 {
		f1 = 2 * prec * rec / (prec + rec)
	}
	return ClassificationSummary{Precision: prec, Recall: rec, F1: f1, PassedGate: f1 >= minF1}
}

func Percentile(values []float64, p float64) float64 {
	if len(values) == 0 {
		return 0
	}
	cp := append([]float64(nil), values...)
	sort.Float64s(cp)
	idx := int(math.Ceil((p/100.0)*float64(len(cp)))) - 1
	if idx < 0 {
		idx = 0
	}
	if idx >= len(cp) {
		idx = len(cp) - 1
	}
	return cp[idx]
}

func IQROutlierCount(values []float64) int {
	if len(values) < 4 {
		return 0
	}
	q1 := Percentile(values, 25)
	q3 := Percentile(values, 75)
	iqr := q3 - q1
	low, high := q1-1.5*iqr, q3+1.5*iqr
	count := 0
	for _, v := range values {
		if v < low || v > high {
			count++
		}
	}
	return count
}

func QualityGatePassed(f1, p95Ms, nullRate, minF1, maxP95Ms, maxNullRate float64) bool {
	return f1 >= minF1 && p95Ms <= maxP95Ms && nullRate <= maxNullRate
}
