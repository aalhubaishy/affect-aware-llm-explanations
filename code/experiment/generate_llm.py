"""Generate LLM explanations (E1, E2 and the additional runs).

Configurations
--------------
E1   standard prompt, free-text output (original study, cell 56)
E2   grounding prompt, strict JSON-schema output, structured validation
     (original study, cells 84, 99-120)
E1R  ablation: E2 grounding system prompt with free-text output
     and the E1 user prompt. Compared with E1 it isolates the grounding
     rules; compared with E2 it isolates the structured-output format.

Usage (needs OPENAI_API_KEY in the environment):
    python code/experiment/generate_llm.py --config E1R --reps 3 \
        --out data/explanations/E1R_Formal_Results.json
    python code/experiment/generate_llm.py --config E2 --temperature 0 \
        --reps 1 --out data/explanations/E2_T0_Results.json

Second-model and identifier-field runs
--------------------------------------
E2ID  E2 with a required "participant_id" field added to the T1 and T2
      output schemas (answers the identifier omission; T1/T2 only).
--provider openrouter  runs any configuration on a non-OpenAI model
      through OpenRouter (needs OPENROUTER_API_KEY). Structured output
      is requested with provider routing that requires json_schema
      support. If an E2/E2ID output fails to parse or fails a check,
      one correction attempt is made, as in the original protocol.

Every finished run is written to the output file straight away, and runs
already in the file are skipped, so an interrupted job can be restarted
safely without repeating paid requests.
"""

import argparse
import copy
import json
import re
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import (E1_SYSTEM_PROMPT, E2_SYSTEM_PROMPT, load_cases,  # noqa: E402
                   build_e1_user_prompt, build_e2_user_prompt)
from e2_validator import E2_OUTPUT_SCHEMAS, validate_e2_structured  # noqa: E402

DEFAULT_MODEL = "gpt-4.1-mini-2025-04-14"
MAX_OUTPUT_TOKENS = 500

def _with_participant_id(schema):
    schema = copy.deepcopy(schema)
    schema["properties"] = {"participant_id": {"type": "string"}, **schema["properties"]}
    schema["required"] = ["participant_id"] + schema["required"]
    return schema


E2ID_SCHEMAS = {t: (_with_participant_id(s) if t in ("T1", "T2") else s)
                for t, s in E2_OUTPUT_SCHEMAS.items()}

CONFIGS = {
    "E1": {"system": E1_SYSTEM_PROMPT, "user": build_e1_user_prompt, "structured": False},
    "E1R": {"system": E2_SYSTEM_PROMPT, "user": build_e1_user_prompt, "structured": False},
    "E2": {"system": E2_SYSTEM_PROMPT, "user": build_e2_user_prompt, "structured": True},
    "E2ID": {"system": E2_SYSTEM_PROMPT, "user": build_e2_user_prompt, "structured": True,
             "schemas": E2ID_SCHEMAS},
}


def now():
    return datetime.now(timezone.utc).isoformat()


def request(client, cfg, case, model, temperature, provider, extra_messages=()):
    messages = [
        {"role": "system", "content": cfg["system"]},
        {"role": "user", "content": cfg["user"](case)},
        *extra_messages,
    ]
    kwargs = dict(model=model, temperature=temperature, messages=messages)
    if provider == "openai":
        kwargs["max_completion_tokens"] = MAX_OUTPUT_TOKENS
    else:
        kwargs["max_tokens"] = MAX_OUTPUT_TOKENS
        kwargs["extra_body"] = {"provider": {"require_parameters": True}}
    if cfg["structured"]:
        task = case["task"]
        schemas = cfg.get("schemas", E2_OUTPUT_SCHEMAS)
        kwargs["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": f"e2_{task.lower()}_output",
                "strict": True,
                "schema": schemas[task],
            },
        }
    start = time.perf_counter()
    response = client.chat.completions.create(**kwargs)
    return response, time.perf_counter() - start, messages


def parse_and_validate(text, case, config):
    """Return (parsed, validation, error)."""
    try:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned[cleaned.find("{"):]
        parsed = json.loads(cleaned)
    except Exception as exc:  # noqa: BLE001
        return None, None, f"JSON parse error: {exc}"
    # The original validators expect exactly the original fields, so the
    # added participant_id is checked separately and removed before them.
    core = {k: v for k, v in parsed.items() if k != "participant_id"}
    validation = validate_e2_structured(core, case)
    if config == "E2ID" and case["task"] in ("T1", "T2"):
        # The prompt shows only the case ID (e.g. "T1_P1"), so accept the
        # participant code on its own or inside the case ID, but not P1 for P10.
        pid = re.escape(case["participant_id"])
        ok = bool(re.search(rf"(^|[^0-9A-Za-z]){pid}($|[^0-9])",
                            str(parsed.get("participant_id", "")).strip()))
        validation["checks"]["participant_id"] = ok
        if not ok:
            validation["failed_checks"].append("participant_id")
            validation["structured_passed"] = False
    return parsed, validation, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=CONFIGS, required=True)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--provider", choices=["openai", "openrouter"], default="openai")
    ap.add_argument("--label", default=None, help="configuration label in run_id")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--tasks", default="T1,T2,T3,T4")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    from openai import OpenAI
    if args.provider == "openai":
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    else:
        client = OpenAI(api_key=os.environ["OPENROUTER_API_KEY"],
                        base_url="https://openrouter.ai/api/v1")

    cfg = CONFIGS[args.config]
    tasks = set(args.tasks.split(","))
    out = Path(args.out)
    records = json.loads(out.read_text()) if out.exists() else []
    done = {r["run_id"] for r in records}
    label = args.label or (args.config if args.temperature == 0.7
                           else f"{args.config}T{args.temperature:g}")

    for case in [c for c in load_cases() if c["task"] in tasks]:
        for rep in range(1, args.reps + 1):
            run_id = f"{label}_{case['case_id']}_R{rep}"
            if run_id in done:
                continue
            for attempt in range(4):  # network retries only
                try:
                    response, latency, messages = request(
                        client, cfg, case, args.model, args.temperature, args.provider)
                    break
                except Exception as exc:  # noqa: BLE001
                    print("  retry after error:", str(exc)[:120])
                    time.sleep(10 * (attempt + 1))
            else:
                print(run_id, "FAILED after retries; rerun the cell later")
                continue
            choice = response.choices[0]
            text = choice.message.content or ""
            record = {
                "run_id": run_id, "case_id": case["case_id"], "task": case["task"],
                "repetition": rep, "configuration": label,
                "provider": args.provider,
                "model_requested": args.model, "model_returned": response.model,
                "temperature": args.temperature, "max_output_tokens": MAX_OUTPUT_TOKENS,
                "system_prompt": cfg["system"], "user_prompt": cfg["user"](case),
                "raw_response": text, "finish_reason": choice.finish_reason,
                "response_id": response.id,
                "input_tokens": getattr(response.usage, "prompt_tokens", None),
                "output_tokens": getattr(response.usage, "completion_tokens", None),
                "latency_seconds": round(latency, 3), "timestamp_utc": now(),
            }
            if cfg["structured"]:
                parsed, validation, error = parse_and_validate(text, case, args.config)
                record["first_attempt_error"] = error
                record["first_attempt_validation"] = validation
                needs_fix = error is not None or not validation["structured_passed"]
                record["correction_attempted"] = needs_fix
                if needs_fix:
                    problem = error or ("These fields do not match the evidence: "
                                        + ", ".join(validation["failed_checks"]))
                    fix = [{"role": "assistant", "content": text},
                           {"role": "user", "content": problem + ". Return a corrected "
                            "response in the required JSON format, using only the evidence."}]
                    response2, _, _ = request(client, cfg, case, args.model,
                                              args.temperature, args.provider, fix)
                    text = response2.choices[0].message.content or ""
                    record["corrected_raw_response"] = text
                    parsed, validation, error = parse_and_validate(text, case, args.config)
                record["parsed_output"] = parsed
                record["validation"] = validation
                record["final_error"] = error
                record["explanation"] = (parsed or {}).get("explanation", "")
            else:
                record["explanation"] = text
            records.append(record)
            tmp = out.with_suffix(".tmp")
            tmp.write_text(json.dumps(records, indent=2, ensure_ascii=False))
            os.replace(tmp, out)
            status = ""
            if cfg["structured"]:
                status = "fixed" if record["correction_attempted"] else "pass"
                if record["final_error"] or not (record["validation"] or {}).get("structured_passed"):
                    status = "FAIL"
            print(run_id, choice.finish_reason, f"{latency:.1f}s", status)

    print(f"Done: {len(records)} records in {out}")


if __name__ == "__main__":
    main()
