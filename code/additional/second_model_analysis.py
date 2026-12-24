"""Second model family (Llama 4 Maverick) and E2 with a participant-ID field.

Inputs
  evaluation/second_model_runs/Second_Model_Claim_Review_FINAL.xlsx   author-reviewed claim labels
  evaluation/second_model_runs/Second_Model_Review_Key_DO_NOT_OPEN.csv links claims to runs
  data/explanations/{E2ID,M2_E1,M2_E1R,M2_E2}_Results.json      generated explanations
  evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv              original E2 (for E2ID vs E2)
  evaluation/completeness/Explanation_Level_Completeness.csv      original E2 completeness

Outputs (results/)
  Second_Model_Per_Explanation.csv, Second_Model_Pooled.csv, Second_Model_Paired.csv,
  Second_Model_Validation_Llama_E2_and_E2ID.csv

Run from the repository root: python code/additional/second_model_analysis.py
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code/additional"))
from new_runs_completeness import score_t1, score_t2, cases  # noqa: E402

RR = ROOT / "evaluation/second_model_runs"
OUT = ROOT / "results"

claims = pd.read_excel(RR / "Second_Model_Claim_Review_FINAL.xlsx", sheet_name="Claims")
claims["label"] = claims.final_label.astype(str).str.strip().str.lower()
key = pd.read_csv(RR / "Second_Model_Review_Key_DO_NOT_OPEN.csv")
cl = claims.merge(key, on=["item_id", "expl_id"])
assert len(cl) == len(claims)

per = cl.groupby(["run_id", "configuration"]).agg(
    eligible_claims=("label", "size"),
    supported_claims=("label", lambda s: (s == "supported").sum()),
    contradicted_claims=("label", lambda s: (s == "contradicted").sum()),
    unverifiable_claims=("label", lambda s: (s == "unverifiable").sum()),
    ambiguous_claims=("label", lambda s: (s == "ambiguous").sum())).reset_index()

# completeness (same requirement lists and rules as the ablation runs)
T1_OVERRIDES = {
    "M2_E1_T1_P4_R1": {"lowest_weighted_stories": 0.0, "lowest_weight": 0.0},  # names US1 as lowest
    # "first identified the most important user story as US7 ... Based on these selections"
    "M2_E1_T1_P9_R1": {"selected_best_story": 1.0},
    "M2_E1_T1_P10_R1": {"selected_best_story": 1.0},
}
T34 = {
    "M2_E1_T3_Aggregated_R1": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                   highest_priority_per_group=1, lowest_priority_per_group=1 / 3,
                                   corresponding_priority_weights=4 / 6),
    "M2_E1R_T3_Aggregated_R1": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                    highest_priority_per_group=1, lowest_priority_per_group=1, corresponding_priority_weights=1),
    "M2_E2_T3_Aggregated_R1": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                   highest_priority_per_group=1, lowest_priority_per_group=1, corresponding_priority_weights=1),
    "M2_E1_T4_Comparison_R1": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                   weight_differences=0, largest_positive_difference=0, largest_negative_difference=0,
                                   noncausal_interpretation=1),
    "M2_E1R_T4_Comparison_R1": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                    weight_differences=0, largest_positive_difference=0, largest_negative_difference=0,
                                    noncausal_interpretation=1),
    "M2_E2_T4_Comparison_R1": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                   weight_differences=2 / 9, largest_positive_difference=1, largest_negative_difference=1,
                                   noncausal_interpretation=1),
}
records, comp = {}, []
for f in ["E2ID_Results.json", "M2_E1_Results.json", "M2_E1R_Results.json", "M2_E2_Results.json"]:
    for r in json.loads((ROOT / "data/explanations" / f).read_text()):
        records[r["run_id"]] = r
        ev = cases[r["case_id"]]["evidence"]
        t = r["explanation"]
        if r["task"] == "T1":
            sc = score_t1(r["run_id"], t, ev); sc.update(T1_OVERRIDES.get(r["run_id"], {}))
        elif r["task"] == "T2":
            sc = score_t2(t, ev)
        else:
            sc = T34[r["run_id"]]
        subst = {k: v for k, v in sc.items() if k != "participant_identifier"}
        comp.append(dict(run_id=r["run_id"], completeness_pct=100 * np.mean(list(sc.values())),
                         substantive_completeness_pct=100 * np.mean(list(subst.values())),
                         **{f"req_{k}": v for k, v in sc.items()}))
per = per.merge(pd.DataFrame(comp), on="run_id")
per["case_id"] = per.run_id.map(lambda x: records[x]["case_id"])
per["task"] = per.case_id.str[:2]
per["word_count"] = per.run_id.map(lambda x: len(records[x]["explanation"].split()))
per["EF"] = 100 * per.supported_claims / per.eligible_claims
per.to_csv(OUT / "Second_Model_Per_Explanation.csv", index=False)

order = ["M2_E1", "M2_E1R", "M2_E2", "E2ID"]
pooled = per.groupby("configuration").agg(
    explanations=("run_id", "size"), eligible=("eligible_claims", "sum"), supported=("supported_claims", "sum"),
    contradicted=("contradicted_claims", "sum"), unverifiable=("unverifiable_claims", "sum"),
    ambiguous=("ambiguous_claims", "sum"), claims_per_expl=("eligible_claims", "mean"),
    supported_per_expl=("supported_claims", "mean"), words=("word_count", "mean"),
    primary_EC=("completeness_pct", "mean"), substantive_EC=("substantive_completeness_pct", "mean")).loc[order]
pooled["pooled_EF"] = 100 * pooled.supported / pooled.eligible
pooled.round(2).to_csv(OUT / "Second_Model_Pooled.csv")

# original E2 (3 runs per case) for the E2ID comparison
oe = pd.read_csv(ROOT / "evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv")
oe = oe[oe.configuration == "E2"].copy()
oe["case_id"] = oe.run_id.str.replace(r"^[A-Z0-9]+_(T[1-4]_[A-Za-z0-9]+)_R\d$", r"\1", regex=True)
oe["EF"] = 100 * oe.supported_claims / oe.eligible_claims
oc = pd.read_csv(ROOT / "evaluation/completeness/Explanation_Level_Completeness.csv")
oc = oc[oc.configuration == "E2"][["run_id", "completeness_pct", "substantive_completeness_pct"]]
oe = oe.merge(oc, on="run_id")
oe["eligible_claims"] = oe.eligible_claims
e2 = oe.groupby("case_id")[["EF", "completeness_pct", "substantive_completeness_pct", "eligible_claims"]].mean()

case = per.pivot_table(index="case_id", columns="configuration",
                       values=["EF", "completeness_pct", "substantive_completeness_pct", "eligible_claims", "word_count"])


def test(d):
    d = np.asarray(d, float)
    t = stats.ttest_1samp(d, 0) if d.std() > 0 else None
    ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d)) if t else (d.mean(), d.mean())
    pw = stats.wilcoxon(d).pvalue if np.any(d != 0) else np.nan
    return d.mean(), ci[0], ci[1], (t.pvalue if t else np.nan), pw


rows = []
for a, b, label in [("M2_E1R", "M2_E1", "Llama: grounding rules alone"),
                    ("M2_E2", "M2_E1R", "Llama: structured output, given the rules"),
                    ("M2_E2", "M2_E1", "Llama: full E2 package")]:
    for m in ["EF", "completeness_pct", "substantive_completeness_pct", "eligible_claims", "word_count"]:
        d = (case[(m, a)] - case[(m, b)]).dropna()
        md, lo, hi, pt, pw = test(d)
        rows.append(dict(comparison=f"{a} - {b}", meaning=label, measure=m, n_cases=len(d),
                         mean_A=case[(m, a)].mean(), mean_B=case[(m, b)].mean(),
                         mean_diff=md, ci_low=lo, ci_high=hi, p_t=pt, p_wilcoxon=pw))
for m in ["EF", "completeness_pct", "substantive_completeness_pct", "eligible_claims"]:
    d = (case[(m, "E2ID")] - e2[m]).dropna()
    md, lo, hi, pt, pw = test(d)
    rows.append(dict(comparison="E2ID - E2", meaning="E2 with a participant-ID field vs original E2 (T1-T2)",
                     measure=m, n_cases=len(d), mean_A=case[(m, "E2ID")].dropna().mean(), mean_B=e2.loc[d.index, m].mean(),
                     mean_diff=md, ci_low=lo, ci_high=hi, p_t=pt, p_wilcoxon=pw))
paired = pd.DataFrame(rows)
ef = (paired.measure == "EF") & paired.comparison.str.startswith("M2")
p = paired.loc[ef, "p_wilcoxon"].fillna(1).values
o = np.argsort(p); adj = np.empty_like(p); run = 0
for k, i in enumerate(o):
    run = max(run, min(1, (len(p) - k) * p[i])); adj[i] = run
paired.loc[ef, "p_holm_EF"] = adj
paired.to_csv(OUT / "Second_Model_Paired.csv", index=False)

val = pd.DataFrame([dict(run_id=k, task=r["task"], first_attempt_error=(r.get("first_attempt_error") or "")[:60],
                         first_finish_reason=r["finish_reason"], correction_attempted=r.get("correction_attempted"),
                         final_passed=(r.get("validation") or {}).get("structured_passed"))
                    for k, r in records.items() if k.startswith(("M2_E2", "E2ID"))])
val.to_csv(OUT / "Second_Model_Validation_Llama_E2_and_E2ID.csv", index=False)

pd.set_option("display.width", 250)
print(pooled.round(2).to_string()); print()
print(paired.round(4).to_string(index=False)); print()
print(val.groupby(val.run_id.str[:4])[["correction_attempted", "final_passed"]].sum())
