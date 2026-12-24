#!/usr/bin/env python3
"""Independently verify final paired explanation-completeness statistics."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]

source = pd.read_csv(
    ROOT / "evaluation/completeness/Case_Level_Completeness.csv"
)

reference = pd.read_csv(
    ROOT / "evaluation/final/NA_EC_Paired_Statistics.csv"
).set_index("metric")

metrics = {
    "EC_primary": "primary_difference",
    "EC_substantive": "substantive_difference",
}

assert len(source) == 26
assert source["case_id"].nunique() == 26

all_passed = True

print("STEP 20 — COMPLETENESS VERIFICATION")
print("=" * 75)

for metric, column in metrics.items():
    differences = pd.to_numeric(
        source[column], errors="raise"
    ).to_numpy(dtype=float)

    assert np.isfinite(differences).all()

    n = len(differences)
    mean = differences.mean()
    sd = differences.std(ddof=1)
    se = sd / np.sqrt(n)

    tcrit = stats.t.ppf(0.975, n - 1)
    tstat = mean / se
    pvalue = 2 * stats.t.sf(abs(tstat), n - 1)

    results = {
        "evaluable_cases": n,
        "mean_difference_E2_minus_E1": mean,
        "sd_difference": sd,
        "ci95_lower": mean - tcrit * se,
        "ci95_upper": mean + tcrit * se,
        "t_statistic": tstat,
        "degrees_of_freedom": n - 1,
        "p_value": pvalue,
        "cohens_dz": mean / sd,
    }

    expected = reference.loc[metric]

    print(f"\n{metric}")
    metric_passed = True

    for field, calculated in results.items():
        reported = float(expected[field])
        passed = np.isclose(
            calculated, reported,
            rtol=0,
            atol=0.00001
        )
        metric_passed &= passed

        print(
            f"{field:32} "
            f"Calculated: {calculated:12.6f} "
            f"Reported: {reported:12.6f} "
            f"{'PASS' if passed else 'FAIL'}"
        )

    print("RESULT:", "PASS" if metric_passed else "FAIL")
    all_passed &= metric_passed

print("\n" + "=" * 75)
print("OVERALL:", "PASS" if all_passed else "FAIL")

if not all_passed:
    raise SystemExit(1)
