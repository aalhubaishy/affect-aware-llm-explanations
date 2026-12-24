# ============================================================
# CELL 1 - setup: keys, find the repository, install the new script
# (first drag generate_llm.py into the Colab Files panel)
# ============================================================
import os, glob, shutil, subprocess
from google.colab import userdata

def secret(*names):
    for n in names:
        try:
            v = userdata.get(n)
            if v:
                return v
        except Exception:
            pass
    return None

os.environ["OPENAI_API_KEY"] = secret("OP", "OPENAI_API_KEY") or ""
os.environ["OPENROUTER_API_KEY"] = secret("OPENROUTER_API_KEY", "OPENROUTER", "OR", "openrouter") or ""
print("OpenAI key:", bool(os.environ["OPENAI_API_KEY"]),
      "| OpenRouter key:", bool(os.environ["OPENROUTER_API_KEY"]))

hits = glob.glob("/content/**/code/experiment/cases.py", recursive=True)
assert hits, "Repository not found: upload and unzip BWM_LLM_Repository_R1.zip first"
REPO = hits[0].rsplit("/code/experiment", 1)[0]
new_script = max(glob.glob("/content/generate_llm*.py"), key=os.path.getmtime)
shutil.copy(new_script, f"{REPO}/code/experiment/generate_llm.py")
os.chdir(REPO)
subprocess.run(["pip", "-q", "install", "openai"], check=False)
print("Repository:", REPO, "| script installed from", new_script)


# ============================================================
# CELL 2 - choose the second model family (non-OpenAI, non-Google)
# ============================================================
import requests
models = requests.get("https://openrouter.ai/api/v1/models", timeout=60).json()["data"]
ok = {m["id"]: m for m in models
      if {"response_format", "structured_outputs"} <= set(m.get("supported_parameters") or [])}
PREFERRED = ["meta-llama/llama-4-maverick", "meta-llama/llama-3.3-70b-instruct",
             "mistralai/mistral-medium-3.1", "mistralai/mistral-large-2411",
             "qwen/qwen3-235b-a22b-2507", "qwen/qwen-2.5-72b-instruct"]
SECOND_MODEL = next((m for m in PREFERRED if m in ok), None)
print("Chosen second model:", SECOND_MODEL)
print("Other candidates:", [m for m in ok if m.split("/")[0] in ("meta-llama", "mistralai", "qwen")][:15])


# ============================================================
# CELL 3 - E2 with a participant_id field (gpt-4.1-mini, T1 and T2, 1 run per case)
# ============================================================
!python code/experiment/generate_llm.py --config E2ID --tasks T1,T2 --reps 1 \
    --out data/explanations/E2ID_Results.json


# ============================================================
# CELL 4 - second model family: E1, E1R, E2 (1 run per case, temperature 0.7)
# ============================================================
for cfg in ["E1", "E1R", "E2"]:
    !python code/experiment/generate_llm.py --provider openrouter --model {SECOND_MODEL} \
        --config {cfg} --label M2_{cfg} --reps 1 \
        --out data/explanations/M2_{cfg}_Results.json


# ============================================================
# CELL 5 - check and download the four result files
# ============================================================
import json, zipfile
from google.colab import files
names = ["E2ID_Results.json", "M2_E1_Results.json", "M2_E1R_Results.json", "M2_E2_Results.json"]
for n in names:
    d = json.load(open(f"data/explanations/{n}"))
    print(n, len(d), "records | model:", {r["model_returned"] for r in d},
          "| empty:", sum(not r.get("explanation") for r in d))
with zipfile.ZipFile("/content/Second_Model_Runs.zip", "w") as z:
    for n in names:
        z.write(f"data/explanations/{n}", n)
files.download("/content/Second_Model_Runs.zip")
