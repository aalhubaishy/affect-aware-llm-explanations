"""Claim-level results for the ablation and temperature-0 runs (E1R, E1_T0, E2_T0).

Inputs
  evaluation/ablation_runs/Ablation_Runs_Claim_Review_FINAL.xlsx  author-reviewed labels
  evaluation/ablation_runs/Ablation_Runs_Review_Key.csv          links claims to runs
  evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv         original E1 and E2

Outputs (results/)
  Ablation_T0_Per_Explanation.csv
  Ablation_T0_Pooled.csv
  Ablation_T0_Paired.csv

Case-level paired comparisons follow the original analysis: repetitions are
averaged within each of the 26 cases, the case is the unit, and paired
t-tests are reported with Wilcoxon signed-rank tests and Holm correction
across the comparisons in this table.

Run from the repository root: python code/additional/new_runs_analysis.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
RR = ROOT / "evaluation" / "ablation_runs"
OUT = ROOT / "results"

claims = pd.read_excel(RR / "Ablation_Runs_Claim_Review_FINAL.xlsx", sheet_name="Claims")
claims["label"] = claims["final_label"].astype(str).str.strip().str.lower()
key = pd.read_csv(RR / "Ablation_Runs_Review_Key.csv")
new = claims.merge(key, on=["item_id", "expl_id"])
assert len(new) == len(claims)

per_new = new.groupby(["run_id", "configuration"]).agg(
    eligible_claims=("label", "size"),
    supported_claims=("label", lambda s: (s == "supported").sum()),
    contradicted_claims=("label", lambda s: (s == "contradicted").sum()),
).reset_index()

orig = pd.read_csv(ROOT / "evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv")
orig = orig.rename(columns={"configuration": "configuration"})
reg = pd.read_csv(ROOT / "evaluation/final/Unified_Eligible_Claim_Register.csv")
contr = reg[reg.label == "contradicted"].groupby("run_id").size()
orig["contradicted_claims"] = orig.run_id.map(contr).fillna(0).astype(int)
per = pd.concat([orig[["run_id", "configuration", "eligible_claims", "supported_claims", "contradicted_claims"]],
                 per_new], ignore_index=True)
per["configuration"] = per.configuration.replace({"E1T0": "E1_T0", "E2T0": "E2_T0"})
per["case_id"] = per.run_id.str.replace(r"^[A-Z0-9]+_(T[1-4]_[A-Za-z0-9]+)_R\d$", r"\1", regex=True)
per["task"] = per.case_id.str[:2]
per["EF"] = 100 * per.supported_claims / per.eligible_claims
per["EF_contradictions_only"] = 100 * (1 - per.contradicted_claims / per.eligible_claims)

texts = {}
for f, col in [("E1_Formal_Results.json", "explanation"), ("E2_Formal_Results.json", "final_explanation"),
               ("E1R_Formal_Results.json", "explanation"), ("E1_T0_Results.json", "explanation"),
               ("E2_T0_Results.json", "explanation")]:
    for r in json.loads((ROOT / "data/explanations" / f).read_text()):
        texts[r["run_id"]] = r[col]
per["word_count"] = per.run_id.map(lambda r: len(texts[r].split()))
per.to_csv(OUT / "Ablation_T0_Per_Explanation.csv", index=False)

order = ["E1", "E1R", "E2", "E1_T0", "E2_T0"]
pooled = per.groupby("configuration").agg(
    explanations=("run_id", "size"), eligible=("eligible_claims", "sum"),
    supported=("supported_claims", "sum"), contradicted=("contradicted_claims", "sum"),
    claims_per_expl=("eligible_claims", "mean"), supported_per_expl=("supported_claims", "mean"),
    words=("word_count", "mean")).loc[order]
pooled["pooled_EF"] = 100 * pooled.supported / pooled.eligible
pooled.round(2).to_csv(OUT / "Ablation_T0_Pooled.csv")

measures = ["EF", "EF_contradictions_only", "supported_claims", "eligible_claims", "word_count"]
case = per.groupby(["case_id", "configuration"])[measures].mean().unstack()


def rbc(d):
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()


comparisons = [("E1R", "E1", "grounding rules alone (free text)"),
               ("E2", "E1R", "structured output, given the rules"),
               ("E2", "E1", "full E2 package (original comparison)"),
               ("E1_T0", "E1", "E1: temperature 0 vs 0.7"),
               ("E2_T0", "E2", "E2: temperature 0 vs 0.7"),
               ("E2_T0", "E1_T0", "E2 vs E1 at temperature 0")]
rows = []
for a, b, label in comparisons:
    for m in measures:
        d = (case[(m, a)] - case[(m, b)]).dropna().values
        t = stats.ttest_1samp(d, 0) if d.std() > 0 else None
        ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d)) if t else (d.mean(), d.mean())
        pw = stats.wilcoxon(d).pvalue if np.any(d != 0) else np.nan
        rows.append(dict(comparison=f"{a} - {b}", meaning=label, measure=m, n_cases=len(d),
                         mean_A=case[(m, a)].mean(), mean_B=case[(m, b)].mean(), mean_diff=d.mean(),
                         ci_low=ci[0], ci_high=ci[1], p_t=t.pvalue if t else np.nan,
                         p_wilcoxon=pw, rank_biserial=rbc(d)))
paired = pd.DataFrame(rows)
ef = paired.measure == "EF"
p = paired.loc[ef, "p_wilcoxon"].fillna(1).values
o = np.argsort(p)
adj = np.empty_like(p)
running = 0
for rank, i in enumerate(o):
    running = max(running, min(1, (len(p) - rank) * p[i]))
    adj[i] = running
paired.loc[ef, "p_holm_EF"] = adj
paired.to_csv(OUT / "Ablation_T0_Paired.csv", index=False)

pd.set_option("display.width", 220)
print(pooled.round(2).to_string())
print()
print(paired[paired.measure.isin(["EF", "EF_contradictions_only", "word_count"])][
    ["comparison", "measure", "mean_A", "mean_B", "mean_diff", "ci_low", "ci_high", "p_t", "p_wilcoxon", "p_holm_EF"]
].round(4).to_string(index=False))
