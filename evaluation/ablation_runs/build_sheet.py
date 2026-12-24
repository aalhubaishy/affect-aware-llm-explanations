import json, re, sys
import pandas as pd, numpy as np
sys.path.insert(0, '.')
from c_e1r_t1 import CLAIMS as A1
from c_rest import CLAIMS as A2, CORE, T2_EXTRAS, S
repo = sys.argv[1]
cases = {c['case_id']: c for c in json.load(open(f'{repo}/data/bwm/Explanation_Cases.json'))}
expl = json.load(open('new_expl.json'))
claims = {**A1, **A2}

def nums(t): return [float(x) for x in re.findall(r'-?\d+\.\d+|-?\d+', t)]
def has(t, v, tol):
    return any(abs(x - v) <= tol for x in nums(t))
def check_t2(t, ev):
    def ok_val(v):  # accept values reported at any rounding
        return any(abs(x - v) <= 0.5 * 10 ** -max(1, len(s.split('.')[1]) if '.' in s else 0) + 1e-9
                   for s in re.findall(r'-?\d+\.\d+|-?\d+', t) for x in [float(s)])
    res = [ok_val(ev['positive_affect']), ok_val(ev['negative_affect']), ok_val(ev['affect_difference']),
           ev['affect_classification'].lower() in t.lower(),
           ok_val(ev['consistency_ratio']) and ok_val(ev['consistency_threshold']),
           ('includ' in t.lower()) if ev['inclusion_decision'] == 'Include' else ('exclud' in t.lower())]
    return res

rows_e, rows_c, key = [], [], []
rng = np.random.default_rng(20261206)
order = rng.permutation(len(expl))
missing = []
for n, i in enumerate(order, start=1):
    r = expl[i]; rid = r['run_id']; eid = f"N{n:03d}"
    ev = cases[r['case_id']]['evidence']
    rows_e.append({'expl_id': eid, 'task': r['task'], 'evidence': json.dumps(ev, indent=1), 'explanation': r['text']})
    if r['task'] == 'T2':
        chk = check_t2(r['text'], ev)
        cl = [(c, S if ok else 'contradicted', '' if ok else 'Automatic check did not find the correct value; review') for c, ok in zip(CORE, chk)]
        cl += T2_EXTRAS.get(rid, [])
    else:
        if rid not in claims: missing.append(rid); continue
        cl = claims[rid]
    for j, (c, lab, note) in enumerate(cl, start=1):
        item = f"{eid}-C{j:02d}"
        rows_c.append({'item_id': item, 'expl_id': eid, 'task': r['task'], 'claim': c,
                       'proposed_label': lab, 'proposed_note': note, 'final_label': lab, 'reviewer_note': ''})
        key.append({'item_id': item, 'expl_id': eid, 'run_id': rid, 'configuration': r['cfg']})
print('missing', missing)
ce = pd.DataFrame(rows_c); k = pd.DataFrame(key)
print(len(rows_e), 'explanations', len(ce), 'claims')
print(k.merge(ce, on='item_id').groupby(['configuration', 'proposed_label']).size().unstack(fill_value=0))
ce.to_pickle('claims.pkl'); pd.DataFrame(rows_e).to_pickle('expl.pkl'); k.to_csv('key.csv', index=False)
