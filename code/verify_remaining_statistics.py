#!/usr/bin/env python3
"""Verify paired EF, UCR, readability and explanation-length statistics."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]

paired = pd.read_csv(
    ROOT / "evaluation/final/Paired_Case_Level_EF_UCR.csv"
)

readability = pd.read_csv(
    ROOT / "evaluation/final/Per_Explanation_Readability.csv"
)

assert len(paired) == 26
assert paired["case_id"].nunique() == 26

# Reference values from final manuscript Table 3.
# Comparison tolerances account for reported rounding.
reference = {
    "EF": (8.11, 5.05, 11.16, 1.07),
    "UCR": (-8.11, -11.16, -5.05, -1.07),
    "FRE": (0.01, -2.72, 2.74, 0.00),
    "FKGL": (-0.84, -1.31, -0.37, -0.72),
    "Words": (-36.21, -41.38, -31.03, -2.82),
}

def calculate(metric, differences):
    d = np.asarray(differences, dtype=float)
    assert len(d) == 26
    assert np.isfinite(d).all()

    n = len(d)
    mean = d.mean()
    sd = d.std(ddof=1)
    se = sd / np.sqrt(n)
    tcrit = stats.t.ppf(0.975, n - 1)
    tstat = mean / se
    p = 2 * stats.t.sf(abs(tstat), n - 1)
    dz = mean / sd

    lower = mean - tcrit * se
    upper = mean + tcrit * se

    expected = reference[metric]

    checks = {
        "Mean": np.isclose(mean, expected[0], atol=0.015),
        "CI lower": np.isclose(lower, expected[1], atol=0.015),
        "CI upper": np.isclose(upper, expected[2], atol=0.015),
        "Cohen's dz": np.isclose(dz, expected[3], atol=0.015),
    }

    print(f"\n{metric}")
    print(f"Cases: {n}")
    print(f"Mean difference: {mean:.6f}")
    print(f"95% CI: [{lower:.6f}, {upper:.6f}]")
    print(f"p-value: {p:.6f}")
    print(f"Cohen's dz: {dz:.6f}")
    print("Checks:", checks)

    passed = all(checks.values())
    print("RESULT:", "PASS" if passed else "FAIL")
    return passed

results = []

# EF and UCR are stored as proportions; convert to percentage points.
results.append(
    calculate("EF", paired["EF_difference"] * 100)
)
results.append(
    calculate("UCR", paired["UCR_difference"] * 100)
)

# Calculate case-level means across repetitions.
subset = readability[
    readability["configuration"].isin(["E1", "E2"])
].copy()

assert len(subset) == 156
assert subset["run_id"].nunique() == 156

case_means = (
    subset.groupby(["case_id", "configuration"], as_index=False)
    [["RD_FRE", "RD_FKGL", "word_count"]]
    .mean()
)

assert len(case_means) == 52

for metric, column in [
    ("FRE", "RD_FRE"),
    ("FKGL", "RD_FKGL"),
    ("Words", "word_count"),
]:
    wide = case_means.pivot(
        index="case_id",
        columns="configuration",
        values=column
    )

    assert len(wide) == 26
    assert wide.notna().all().all()

    differences = wide["E2"] - wide["E1"]
    results.append(calculate(metric, differences))

print("\n" + "=" * 75)
print("PASSED:", sum(results), "/", len(results))
print("FAILED:", len(results) - sum(results))

if not all(results):
    raise SystemExit(1)

print("STEP 22 COMPLETE — ALL FIVE METRICS VERIFIED")
