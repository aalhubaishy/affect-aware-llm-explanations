"""Additional sensitivity analyses of evidence faithfulness.

Uses only saved evaluation records; no API calls.
Run from the repository root:  python code/additional/sensitivity_analyses.py

(a) Faithfulness combined with informativeness, so that brevity cannot
       inflate faithfulness: F1-style harmonic mean of EF (precision of
       the claims made) and substantive completeness (recall of required
       facts), and "faithful completeness" = EF x completeness / 100.
(b) Non-independence of T1 and T2 (same 12 participants): participant-
       level analysis (T1 and T2 differences averaged per participant,
       n = 12) and separate T1-only and T2-only analyses.
(c) Consistency-as-reliability claims: EF recomputed with the 12 E1
       claims equating BWM consistency with reliability counted as
       supported, alone and together with the 18 emotional-experience
       claims.
(d) Influence of participant P4: T1 and overall EF analyses with P4's
       cases removed.

Writes results/Sensitivity_*.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results"


def wilcoxon_p(d):
    d = np.asarray(d, float)
    return np.nan if np.allclose(d, 0) else stats.wilcoxon(d, zero_method="wilcox").pvalue


def rank_biserial(d):
    d = np.asarray(d, float)
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()


def paired_row(label, d, **extra):
    d = np.asarray(pd.Series(d).dropna(), float)
    t = stats.ttest_1samp(d, 0) if d.std() > 0 else None
    ci = (stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d))
          if t is not None else (d.mean(), d.mean()))
    return dict(analysis=label, n_units=len(d), mean_difference=d.mean(),
                ci_low=ci[0], ci_high=ci[1], p_t=t.pvalue if t is not None else np.nan,
                p_wilcoxon=wilcoxon_p(d), rank_biserial=rank_biserial(d), **extra)


def case_id(run_id):
    return run_id.str.replace(r"^E[012]_", "", regex=True).str.replace(r"_R\d$", "", regex=True)


# ------------------------------------------------------------------ data
pe = pd.read_csv(ROOT / "evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv")
pe["case_id"] = case_id(pe.run_id)
ec = pd.read_csv(ROOT / "evaluation/completeness/Explanation_Level_Completeness.csv")
t2 = pd.read_csv(ROOT / "evaluation/final/E1_T2_Harmonized_Claim_Register.csv")
st = pd.read_csv(ROOT / "evaluation/numerical/Strict_Case_Level_Accuracy.csv").set_index("case_id")
ra = pd.read_csv(ROOT / "evaluation/numerical/Rounding_Aware_Case_Level_Accuracy.csv").set_index("case_id")
cc = pd.read_csv(ROOT / "evaluation/completeness/Case_Level_Completeness.csv").set_index("case_id")

t2u = t2[(t2.step615_eligible == True) & (t2.step615_classification == "unverifiable")]  # noqa: E712
reliab = t2u[t2u.claim_type == "broader_reliability"].groupby("run_id").size()
emotion = t2u[t2u.claim_type.isin(["subjective_emotional_state", "subjective_experience"])].groupby("run_id").size()
assert reliab.sum() == 12 and emotion.sum() == 18

pe["sup_reliab"] = pe.supported_claims + pe.run_id.map(reliab).fillna(0)
pe["sup_both"] = pe.sup_reliab + pe.run_id.map(emotion).fillna(0)
pe["EF"] = 100 * pe.supported_claims / pe.eligible_claims
pe["EF_reliability_supported"] = 100 * pe.sup_reliab / pe.eligible_claims
pe["EF_reliability_and_emotion_supported"] = 100 * pe.sup_both / pe.eligible_claims

df = pe.merge(ec[["run_id", "completeness_pct", "substantive_completeness_pct"]], on="run_id")
assert len(df) == 156
df["F_faith_complete"] = 2 * df.EF * df.substantive_completeness_pct / (df.EF + df.substantive_completeness_pct)
df["faithful_completeness"] = df.EF * df.substantive_completeness_pct / 100
df["F_faith_complete_primaryEC"] = 2 * df.EF * df.completeness_pct / (df.EF + df.completeness_pct)

measures = ["EF", "EF_reliability_supported", "EF_reliability_and_emotion_supported",
            "supported_claims", "eligible_claims", "substantive_completeness_pct",
            "F_faith_complete", "faithful_completeness", "completeness_pct",
            "F_faith_complete_primaryEC"]
case = df.groupby(["case_id", "configuration"])[measures].mean().unstack()
case["task"] = case.index.str[:2]
diff = pd.DataFrame({m: case[(m, "E2")] - case[(m, "E1")] for m in measures})
diff["task"] = case["task"]
diff["participant"] = np.where(diff.task.isin(["T1", "T2"]), diff.index.str[3:], np.nan)

# ------------------------- (a) and (c): informativeness and coding (all 26 cases)
rows = []
for m in measures:
    rows.append(paired_row(m, diff[m], E1_mean=case[(m, "E1")].mean(), E2_mean=case[(m, "E2")].mean()))
tot = pe.groupby("configuration")[["supported_claims", "sup_reliab", "sup_both", "eligible_claims"]].sum()
pooled = pd.DataFrame({
    "pooled_EF_primary": 100 * tot.supported_claims / tot.eligible_claims,
    "pooled_EF_reliability_supported": 100 * tot.sup_reliab / tot.eligible_claims,
    "pooled_EF_reliability_and_emotion_supported": 100 * tot.sup_both / tot.eligible_claims,
}).T
r48 = pd.DataFrame(rows)
r48.to_csv(OUT / "Sensitivity_Informativeness_and_Coding.csv", index=False)
pooled.to_csv(OUT / "Sensitivity_Pooled_EF_Codings.csv")

# ------------------------------------------------ (b) participant level
outcomes = {
    "EF_pp": diff["EF"],
    "NA_strict_pp": st.paired_difference * 100,
    "NA_rounding_aware_pp": ra.paired_difference * 100,
    "EC_primary_pp": cc.primary_difference,
    "EC_substantive_pp": cc.substantive_difference,
}
ind = pd.DataFrame(outcomes)
ind["task"] = ind.index.str[:2]
ind["participant"] = ind.index.str[3:]
rows = []
for name, s in outcomes.items():
    s = ind[name]
    t12 = ind[ind.task.isin(["T1", "T2"])]
    per_participant = t12.groupby("participant")[name].mean()
    rows.append(paired_row(f"{name} | participant level (T1+T2 averaged)", per_participant))
    rows.append(paired_row(f"{name} | T1 only", ind.loc[ind.task == "T1", name]))
    rows.append(paired_row(f"{name} | T2 only", ind.loc[ind.task == "T2", name]))
r5 = pd.DataFrame(rows)
r5.to_csv(OUT / "Sensitivity_Participant_Level.csv", index=False)

# ------------------------------------------------ (d) excluding P4
rows = []
t1 = pe[pe.task == "T1"]
for label, sub in [("T1 pooled, all participants", t1),
                   ("T1 pooled, excluding P4", t1[t1.case_id != "T1_P4"])]:
    g = sub.groupby("configuration")[["supported_claims", "eligible_claims"]].sum()
    rows.append(dict(analysis=label,
                     E1_pooled_EF=100 * g.loc["E1"].supported_claims / g.loc["E1"].eligible_claims,
                     E2_pooled_EF=100 * g.loc["E2"].supported_claims / g.loc["E2"].eligible_claims,
                     E1_unsupported=int(g.loc["E1"].eligible_claims - g.loc["E1"].supported_claims)))
p4_pooled = pd.DataFrame(rows)
case_rows = [
    paired_row("EF_pp | T1 cases, all (n=12)", diff.loc[diff.task == "T1", "EF"]),
    paired_row("EF_pp | T1 cases, excluding P4 (n=11)", diff.loc[(diff.task == "T1") & (diff.index != "T1_P4"), "EF"]),
    paired_row("EF_pp | all cases, excluding P4 (n=24)", diff.loc[~diff.index.isin(["T1_P4", "T2_P4"]), "EF"]),
]
p4 = pd.concat([p4_pooled, pd.DataFrame(case_rows)], ignore_index=True)
p4.to_csv(OUT / "Sensitivity_Excluding_P4.csv", index=False)

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 20)
for title, table in [("Informativeness and coding", r48), ("Pooled EF by coding", pooled), ("Participant level", r5), ("Excluding P4", p4)]:
    print(f"\n=== {title} ===")
    print(table.round(4).to_string())
