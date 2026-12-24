"""Independent LLM coder for the blinded re-coding sample (coding-reliability check).

Codes every claim in evaluation/recoding/Recoding_Sheet_BLINDED.xlsx with
a model from a provider other than OpenAI, because both the evaluated
model and the assistant used during the original coding are OpenAI
models. The coder sees only the frozen protocol rules, the case evidence,
the explanation and the claims, never the configuration or the original
labels. Temperature 0; every request and response is archived.

Usage:
    # Google Gemini (needs GEMINI_API_KEY)
    pip install google-genai
    python code/additional/llm_coder.py --provider google --model gemini-3.7-flash
    # the same Gemini model through OpenRouter (needs OPENROUTER_API_KEY)
    pip install openai
    python code/additional/llm_coder.py --provider openrouter --model google/gemini-3.7-flash
    # Anthropic Claude (needs ANTHROPIC_API_KEY)
    pip install anthropic
    python code/additional/llm_coder.py --provider anthropic --model claude-opus-5-5
Output:
    evaluation/recoding/LLM_Coder_Labels.csv
    evaluation/recoding/LLM_Coder_Raw.json
"""

import argparse
import json
import os
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
REC = ROOT / "evaluation" / "recoding"
LABELS = ["supported", "contradicted", "unverifiable", "ambiguous"]


def system_prompt():
    rules = json.loads((ROOT / "evaluation/protocols/Factual_Faithfulness_Coding_Protocol_v1.json")
                       .read_text())["post_hoc_operational_rules"]
    lines = "\n".join(f"- {k}: {v}" for k, v in rules.items())
    return (
        "You are an independent annotator verifying factual claims in explanations of "
        "Best-Worst Method (BWM) prioritization results against structured reference evidence.\n\n"
        "Classify each claim with exactly one label:\n"
        "- supported: directly established or logically justified by the evidence\n"
        "- contradicted: inconsistent with the evidence\n"
        "- unverifiable: a substantive assertion the evidence neither establishes nor contradicts "
        "(for example, statements about a participant's feelings, motivations or reliability that go "
        "beyond the recorded scores and decisions)\n"
        "- ambiguous: the wording admits both a supported and an unsupported reading\n\n"
        f"Coding protocol rules:\n{lines}\n\n"
        "Judge each claim only against the evidence given. Return JSON only: "
        '{"labels": [{"item_id": "...", "label": "...", "reason": "..."}]}'
    )


def user_prompt(expl, claims):
    items = "\n".join(f'{r.item_id}: {r.claim}' for r in claims.itertuples())
    return (f"Task: {expl.task}\n\nEvidence:\n{expl.evidence}\n\n"
            f"Explanation:\n{expl.explanation}\n\nClaims to classify:\n{items}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", choices=["google", "openrouter", "anthropic"], default="google")
    ap.add_argument("--model", required=True)
    ap.add_argument("--sheet", default=str(REC / "Recoding_Sheet_BLINDED.xlsx"))
    args = ap.parse_args()

    if args.provider == "google":
        from google import genai
        from google.genai import types
        gclient = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

        def call(system, prompt):
            for attempt in range(6):
                try:
                    r = gclient.models.generate_content(
                        model=args.model, contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=system, temperature=0,
                            response_mime_type="application/json"))
                    return r.text, getattr(r, "model_version", None) or args.model
                except Exception as exc:  # rate limits (429) and temporary overload (500/503) are retried
                    transient = any(k in str(exc) for k in ("429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE", "500"))
                    if not transient or attempt == 5:
                        raise
                    wait = 20 * (attempt + 1)
                    print(f"  temporary API error, waiting {wait}s")
                    time.sleep(wait)
    elif args.provider == "openrouter":
        from openai import OpenAI
        oclient = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])

        def call(system, prompt):
            for attempt in range(6):
                try:
                    r = oclient.chat.completions.create(
                        model=args.model, temperature=0,
                        response_format={"type": "json_object"},
                        messages=[{"role": "system", "content": system},
                                  {"role": "user", "content": prompt}])
                    return r.choices[0].message.content, r.model
                except Exception as exc:
                    if attempt == 5:
                        raise
                    wait = 15 * (attempt + 1)
                    print(f"  temporary API error ({type(exc).__name__}), waiting {wait}s")
                    time.sleep(wait)
    else:
        import anthropic
        aclient = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

        def call(system, prompt):
            m = aclient.messages.create(model=args.model, max_tokens=4000, temperature=0, system=system,
                                        messages=[{"role": "user", "content": prompt}])
            return m.content[0].text, m.model

    expl = pd.read_excel(args.sheet, sheet_name="Explanations")
    claims = pd.read_excel(args.sheet, sheet_name="Claims")
    raw_path = REC / "LLM_Coder_Raw.json"
    raw = json.loads(raw_path.read_text()) if raw_path.exists() else {}
    system = system_prompt()

    for e in expl.itertuples():
        if e.sample_id in raw:
            continue
        cl = claims[claims.sample_id == e.sample_id]
        prompt = user_prompt(e, cl)
        text, model_used = call(system, prompt)
        raw[e.sample_id] = {"provider": args.provider, "model": model_used,
                            "system": system, "prompt": prompt, "response": text}
        raw_path.write_text(json.dumps(raw, indent=2, ensure_ascii=False))
        print(e.sample_id, "done")

    rows = []
    for sid, r in raw.items():
        body = r["response"]
        body = body[body.index("{"): body.rindex("}") + 1]
        for item in json.loads(body)["labels"]:
            label = item["label"].strip().lower()
            assert label in LABELS, (sid, label)
            rows.append({"item_id": item["item_id"], "classification": label, "reason": item.get("reason", "")})
    out = pd.DataFrame(rows)
    missing = set(claims.item_id) - set(out.item_id)
    assert not missing, f"missing labels: {sorted(missing)[:5]}"
    out.to_csv(REC / "LLM_Coder_Labels.csv", index=False)
    print(f"{len(out)} labels written")


if __name__ == "__main__":
    main()
