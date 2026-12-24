#!/usr/bin/env python3
"""Recalculate final case-level NA and EC paired statistics.

Requires pandas, numpy and scipy.
Run from the repository root:
    python code/verify_paired_statistics.py

No OpenAI API access required.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]

sources = {
    "NA_strict": (
        "evaluation/numerical/Strict_Case_Level_Accuracy.csv",
        100.0
    ),
    "NA_rounding_aware": (
        "evaluation/numerical/Rounding_Aware_Case_Level_Accuracy.csv",
        100.0
    ),
}

def paired_summary(values):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    n = len(values)
    mean = values.mean()
    sd = values.std(ddof=1)
    se = sd / np.sqrt(n)
    tcrit = stats.t.ppf(0.975, df=n - 1)
    tstat = mean / se
    p = 2 * stats.t.sf(abs(tstat), df=n - 1)
    return {
        "n": n,
        "mean": mean,
        "ci_lower": mean - tcrit * se,
        "ci_upper": mean + tcrit * se,
        "p": p,
        "dz": mean / sd,
    }

def verify(metric, differences, reference):
    result = paired_summary(differences)
    print(f"\n{metric}")
    print(f"Cases: {result['n']}")
    print(f"Difference: {result['mean']:.6f}")
    print(
        f"95% CI: [{result['ci_lower']:.6f}, "
        f"{result['ci_upper']:.6f}]"
    )
    print(f"p-value: {result['p']:.6f}")
    print(f"Cohen's dz: {result['dz']:.6f}")

    for key, expected in reference.items():
        assert np.isclose(
            result[key], expected, atol=0.02
        ), f"{metric}: {key} mismatch"

    print("PASS")
    return result

for metric, (relative_path, multiplier) in sources.items():
    df = pd.read_csv(ROOT / relative_path)
    assert len(df) == 26
    assert df["case_id"].nunique() == 26

    differences = (
        df["E2_accuracy"] - df["E1_accuracy"]
    ) * multiplier

    reference = {
        "NA_strict": {"mean": 39.102564},
        "NA_rounding_aware": {"mean": 3.846154},
    }[metric]

    verify(metric, differences, reference)

print("\nAll numerical-accuracy checks passed.")
