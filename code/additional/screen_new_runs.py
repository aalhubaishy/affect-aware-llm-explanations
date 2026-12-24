"""Quick automated screen of the ablation and temperature-0 runs (not a substitute for claim coding).

Counts, per configuration: explanations, mean word count, and T2
explanations containing wording that was coded unverifiable in the
original study (emotional experience, reliability, suitability).
Run from the repository root: python code/additional/screen_new_runs.py
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "data" / "explanations"
FILES = {"E1": ("E1_Formal_Results.json", "explanation"),
         "E2": ("E2_Formal_Results.json", "final_explanation"),
         "E1R": ("E1R_Formal_Results.json", "explanation"),
         "E1_T0": ("E1_T0_Results.json", "explanation"),
         "E2_T0": ("E2_T0_Results.json", "explanation")}
PATTERNS = {
    "emotional_experience": r"\b(experienc\w*|felt|feel\w*|emotional state|mood)\b",
    "reliability": r"\b(reliab\w*|trustworth\w*|dependab\w*)\b",
    "suitability": r"\b(suitab\w*|quality criteria|deemed)\b",
}
rows = []
for cfg, (f, col) in FILES.items():
    for r in json.loads((E / f).read_text()):
        text = r[col]
        row = {"configuration": cfg, "run_id": r["run_id"], "task": r["task"],
               "words": len(text.split())}
        for k, p in PATTERNS.items():
            row[k] = bool(re.search(p, text, re.I)) if r["task"] == "T2" else False
        rows.append(row)
df = pd.DataFrame(rows)
t2 = df[df.task == "T2"]
summary = df.groupby("configuration").agg(explanations=("run_id", "size"), mean_words=("words", "mean"))
for k in PATTERNS:
    summary[f"T2_{k}_pct"] = 100 * t2.groupby("configuration")[k].mean()
summary["T2_any_flag_pct"] = 100 * t2.assign(any=t2[list(PATTERNS)].any(axis=1)).groupby("configuration")["any"].mean()
summary = summary.loc[list(FILES)].round(1)
summary.to_csv(ROOT / "results" / "Ablation_T0_Screen.csv")
print(summary.to_string())
