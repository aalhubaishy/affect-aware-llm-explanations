#!/usr/bin/env python3
"""Robustness analyses: Wilcoxon/Holm, EF sensitivity, cluster bootstrap, precision.

Run from the repository root:  python code/robustness_analyses.py
Requires numpy, pandas, scipy. Uses only saved outputs; no API calls.
Writes the Table_*, Pooled_EF_Bootstrap and E1_T2_* files in results/
"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
rng = np.random.default_rng(20261109)

def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); n = len(p); adj = np.empty(n); run = 0.0
    for i, j in enumerate(o):
        run = max(run, min(1.0, (n - i) * p[j])); adj[j] = run
    return adj

def wilcoxon_p(d):
    d = np.asarray(d, float)
    return np.nan if np.all(d == 0) else stats.wilcoxon(d, zero_method="wilcox").pvalue

def rank_biserial(d):
    d = np.asarray(d, float); d = d[d != 0]
    if len(d) == 0: return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()

# ---------- case-level paired differences (E2 - E1) ----------
ef = pd.read_csv(ROOT/"evaluation/final/Paired_Case_Level_EF_UCR.csv").set_index("case_id")
st = pd.read_csv(ROOT/"evaluation/numerical/Strict_Case_Level_Accuracy.csv").set_index("case_id")
ra = pd.read_csv(ROOT/"evaluation/numerical/Rounding_Aware_Case_Level_Accuracy.csv").set_index("case_id")
cc = pd.read_csv(ROOT/"evaluation/completeness/Case_Level_Completeness.csv").set_index("case_id")
rd = pd.read_csv(ROOT/"evaluation/final/Per_Explanation_Readability.csv")
rdc = rd[rd.configuration != "E0"].groupby(["case_id", "configuration"])[["RD_FRE", "RD_FKGL", "word_count"]].mean().unstack()
task = ef["task"]
diffs = pd.DataFrame({
    "NA_strict_pp": st.paired_difference * 100,
    "NA_rounding_aware_pp": ra.paired_difference * 100,
    "EC_primary_pp": cc.primary_difference,
    "EC_substantive_pp": cc.substantive_difference,
    "EF_pp": ef.EF_difference * (100 if ef.EF_difference.abs().max() <= 1 else 1),
    "FRE": rdc[("RD_FRE", "E2")] - rdc[("RD_FRE", "E1")],
    "FKGL": rdc[("RD_FKGL", "E2")] - rdc[("RD_FKGL", "E1")],
    "Word_count": rdc[("word_count", "E2")] - rdc[("word_count", "E1")],
})
diffs["task"] = task

def summarise(df, label):
    rows = []
    for m in [c for c in df.columns if c != "task"]:
        d = df[m].dropna().values
        t = stats.ttest_1samp(d, 0)
        rows.append(dict(subset=label, metric=m, n=len(d), mean=d.mean(), median=np.median(d),
                         p_t=t.pvalue, p_wilcoxon=wilcoxon_p(d), rank_biserial=rank_biserial(d)))
    out = pd.DataFrame(rows); out["p_wilcoxon_holm"] = holm(out.p_wilcoxon.fillna(1)); return out

full = summarise(diffs, "all_26")
sub = summarise(diffs[diffs.task.isin(["T1", "T2"])][["NA_strict_pp", "NA_rounding_aware_pp", "EC_primary_pp", "EC_substantive_pp", "EF_pp", "task"]], "T1_T2_24")
pd.concat([full, sub]).to_csv(OUT/"Table_Paired_Nonparametric_Holm.csv", index=False)

# ---------- EF sensitivity analyses ----------
pe = pd.read_csv(ROOT/"evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv")
t2 = pd.read_csv(ROOT/"evaluation/final/E1_T2_Harmonized_Claim_Register.csv")
t1 = pd.read_csv(ROOT/"evaluation/claims/E1_T1_Clarified_Claims.csv")
t2e = t2[(t2.step615_eligible == True) & (t2.step615_classification == "unverifiable")]
subj = t2e[t2e.claim_type.isin(["subjective_emotional_state", "subjective_experience"])].groupby("run_id").size()
contra = t1[(t1.eligible_for_primary_scoring == True) & (t1.adjudicated_status == "CONTRADICTED")].groupby("run_id").size()
t2e.groupby("claim_type").size().rename("n").to_csv(OUT/"E1_T2_Unverifiable_By_Type.csv")
pe["case_id"] = pe.run_id.str.replace(r"^E[12]_", "", regex=True).str.replace(r"_R\d$", "", regex=True)
pe["EF_primary"] = 100 * pe.supported_claims / pe.eligible_claims
pe["EF_lenient"] = 100 * (pe.supported_claims + pe.run_id.map(subj).fillna(0)) / pe.eligible_claims
pe["EF_contradiction_only"] = 100 * (1 - pe.run_id.map(contra).fillna(0) / pe.eligible_claims)
g = pe.groupby(["case_id", "configuration"])[["EF_primary", "EF_lenient", "EF_contradiction_only", "supported_claims", "eligible_claims"]].mean().unstack()
rows = []
for m in ["EF_primary", "EF_lenient", "EF_contradiction_only", "supported_claims", "eligible_claims"]:
    d = (g[(m, "E2")] - g[(m, "E1")]).values
    rows.append(dict(measure=m, E1_case_mean=g[(m, "E1")].mean(), E2_case_mean=g[(m, "E2")].mean(),
                     mean_difference=d.mean(), p_wilcoxon=wilcoxon_p(d), rank_biserial=rank_biserial(d)))
sens = pd.DataFrame(rows)
# pooled values and case-cluster bootstrap CI for the pooled EF difference
agg = pe.groupby(["case_id", "configuration"])[["supported_claims", "eligible_claims"]].sum().unstack()
cases = agg.index.values; bs = []
for _ in range(10000):
    a = agg.loc[rng.choice(cases, len(cases))].sum()
    bs.append(100 * (a[("supported_claims", "E2")] / a[("eligible_claims", "E2")] - a[("supported_claims", "E1")] / a[("eligible_claims", "E1")]))
tot = pe.groupby("configuration")[["supported_claims", "eligible_claims"]].sum()
sens.attrs = {}
sens.to_csv(OUT/"Table_EF_Sensitivity.csv", index=False)
pd.DataFrame({"pooled_EF_E1": [100*tot.loc["E1"].supported_claims/tot.loc["E1"].eligible_claims],
              "pooled_EF_E2": [100*tot.loc["E2"].supported_claims/tot.loc["E2"].eligible_claims],
              "pooled_EF_E1_lenient": [100*(tot.loc["E1"].supported_claims+subj.sum())/tot.loc["E1"].eligible_claims],
              "E1_contradicted_claims": [int(contra.sum())],
              "bootstrap_ci_low": [np.percentile(bs, 2.5)], "bootstrap_ci_high": [np.percentile(bs, 97.5)]}
             ).to_csv(OUT/"Pooled_EF_Bootstrap.csv", index=False)

# ---------- strict numerical accuracy vs reported decimal precision (T1) ----------
na = pd.read_csv(ROOT/"evaluation/numerical/Explanation_Level_Numerical_Accuracy_20261023T153832Z.csv").set_index("run_id")
rows = []
for f, col in [("E1_Formal_Results.json", "explanation"), ("E2_Formal_Results.json", "final_explanation")]:
    for r in json.load(open(ROOT/"data/explanations"/f)):
        if r["task"] != "T1": continue
        nums = re.findall(r"0\.\d+", r[col])
        dec = min((len(n) - 2 for n in nums), default=None)
        band = "no weights" if dec is None else ("<=2" if dec <= 2 else ("3" if dec == 3 else ">=4"))
        rows.append(dict(configuration=r["configuration"], decimals=band, status=str(na.loc[r["run_id"], "numerical_accuracy_status"])))
dp = pd.DataFrame(rows)
tab = dp.groupby(["configuration", "decimals"]).agg(n=("status", "size"), strict_pass=("status", lambda s: (s == "PASS").sum())).reset_index()
tab.to_csv(OUT/"Table_T1_Strict_Accuracy_By_Precision.csv", index=False)

pd.set_option("display.width", 200)
print(pd.concat([full, sub]).round(5).to_string()); print(sens.round(5).to_string())
print(pd.read_csv(OUT/"Pooled_EF_Bootstrap.csv").round(3).to_string()); print(tab.to_string())
print(t2e.groupby("claim_type").size())
