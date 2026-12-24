"""Check that the released experiment code reproduces the archived study records.

Checks
  1. The 26 cases rebuilt from the released workbook match the evidence
     supplied to the LLM (Explanation_Cases.json) within 1e-12.
  2. E1 and E2 system and user prompts are byte-identical to the archive.
  3. The E0 templates regenerate all 26 archived E0 explanations.
  4. The E2 validator reproduces every archived check (720/720).
  5. Readability scores match the archive (only if textstat is installed).

Run from the repository root:  python code/experiment/verify_reproduction.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cases import (E1_SYSTEM_PROMPT, E2_SYSTEM_PROMPT, REPO, build_cases, load_cases,  # noqa: E402
                   build_e1_user_prompt, build_e2_user_prompt)
from e0_templates import (generate_e0_t1, generate_e0_t2,  # noqa: E402
                          generate_e0_t3, generate_e0_t4)
from e2_validator import validate_e2_structured  # noqa: E402

EXPL = REPO / "data" / "explanations"


def main():
    cases = {c["case_id"]: c for c in load_cases()}
    rebuilt = {c["case_id"]: c for c in build_cases()}

    def close(a, b):
        if isinstance(a, dict):
            return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
        if isinstance(a, float):
            return abs(a - b) < 1e-12
        return a == b
    results = {}
    results["Cases rebuilt from workbook match (tol 1e-12)"] = sum(
        close(cases[k], rebuilt[k]) for k in cases), len(cases)
    e1 = json.loads((EXPL / "E1_Formal_Results.json").read_text())
    e2 = json.loads((EXPL / "E2_Formal_Results.json").read_text())
    e0 = json.loads((EXPL / "E0_Baseline_Explanations.json").read_text())

    results["E1 prompts identical"] = sum(
        r["system_prompt"] == E1_SYSTEM_PROMPT
        and r["user_prompt"] == build_e1_user_prompt(cases[r["case_id"]]) for r in e1), len(e1)
    results["E2 prompts identical"] = sum(
        r["system_prompt"] == E2_SYSTEM_PROMPT
        and r["user_prompt"] == build_e2_user_prompt(cases[r["case_id"]]) for r in e2), len(e2)

    gen = {"T1": generate_e0_t1, "T2": generate_e0_t2, "T3": generate_e0_t3, "T4": generate_e0_t4}
    results["E0 explanations identical"] = sum(
        gen[r["task"]](cases[r["case_id"]]).strip() == r["explanation"].strip() for r in e0), len(e0)

    same = total = 0
    for r in e2:
        out = json.loads(r["initial_response"]["raw_response"])
        new = validate_e2_structured(out, cases[r["case_id"]])
        old = r["initial_validation"]["checks"]
        total += len(old)
        same += sum(new["checks"].get(k) == v for k, v in old.items())
    results["E2 validator checks identical"] = same, total

    try:
        import pandas as pd
        import textstat
        df = pd.read_csv(REPO / "evaluation" / "final" / "Per_Explanation_Readability.csv")
        fre = df["explanation"].apply(textstat.flesch_reading_ease)
        fk = df["explanation"].apply(textstat.flesch_kincaid_grade)
        ok = ((fre - df["RD_FRE"]).abs() < 1e-6) & ((fk - df["RD_FKGL"]).abs() < 1e-6)
        results[f"Readability identical (textstat {textstat.__version__})"] = int(ok.sum()), len(df)
    except ImportError:
        print("textstat not installed: readability check skipped")

    failed = False
    for name, (ok, n) in results.items():
        flag = "OK  " if ok == n else "FAIL"
        failed |= ok != n
        print(f"{flag} {name}: {ok}/{n}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
