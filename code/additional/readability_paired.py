"""Paired comparisons of original and masked readability (R1 #7).

Input: results/Readability_All.csv, produced in Colab with
textstat 0.7.13 (see code/experiment/readability.py for the masking).
Run from the repository root: python code/additional/readability_paired.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
df = pd.read_csv(ROOT / "results/Readability_All.csv")
m = ["FRE", "FRE_masked", "FKGL", "FKGL_masked", "words", "words_per_sentence"]
case = df.groupby(["case_id", "configuration"])[m].mean().unstack()
rows = []
for a, b in [("E2", "E1"), ("E1R", "E1"), ("E2", "E1R"), ("E2_T0", "E1_T0")]:
    for x in m:
        d = (case[(x, a)] - case[(x, b)]).dropna().values
        ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d))
        rows.append(dict(comparison=f"{a} - {b}", measure=x, mean_diff=d.mean(), ci_low=ci[0], ci_high=ci[1],
                         p_t=stats.ttest_1samp(d, 0).pvalue, p_wilcoxon=stats.wilcoxon(d).pvalue,
                         d_z=d.mean() / d.std(ddof=1)))
out = pd.DataFrame(rows)
out.to_csv(ROOT / "results/Readability_Paired.csv", index=False)
print(out.round(3).to_string(index=False))
