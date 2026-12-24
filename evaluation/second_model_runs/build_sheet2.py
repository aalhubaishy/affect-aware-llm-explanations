"""Build the blinded claim-review sheet for the second-model and identifier-field runs (E2ID, M2_E1, M2_E1R, M2_E2)."""
import json, re, sys
import numpy as np, pandas as pd, openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
sys.path.insert(0, '.')
from c2_t1 import CLAIMS as A1
from c2_rest import CLAIMS as A2, CORE, T2_EXTRAS, S

repo = sys.argv[1]
cases = {c['case_id']: c for c in json.load(open(f'{repo}/data/bwm/Explanation_Cases.json'))}
expl = []
for f in ['E2ID_Results.json', 'M2_E1_Results.json', 'M2_E1R_Results.json', 'M2_E2_Results.json']:
    expl += json.load(open(f'{repo}/data/explanations/{f}'))
claims = {**A1, **A2}

def check_t2(t, ev):
    def ok_val(v):
        return any(abs(float(s) - v) <= 0.5 * 10 ** -(len(s.split('.')[1]) if '.' in s else 0) + 1e-9
                   for s in re.findall(r'-?\d+\.\d+|-?\d+', t))
    return [ok_val(ev['positive_affect']), ok_val(ev['negative_affect']), ok_val(ev['affect_difference']),
            ev['affect_classification'].lower() in t.lower(),
            ok_val(ev['consistency_ratio']) and ok_val(ev['consistency_threshold']),
            ('includ' in t.lower()) if ev['inclusion_decision'] == 'Include' else ('exclud' in t.lower())]

rows_e, rows_c, key, missing = [], [], [], []
order = np.random.default_rng(20261214).permutation(len(expl))
for n, i in enumerate(order, start=1):
    r = expl[i]; rid = r['run_id']; eid = f"M{n:03d}"
    ev = cases[r['case_id']]['evidence']
    rows_e.append({'expl_id': eid, 'task': r['task'], 'evidence': json.dumps(ev, indent=1), 'explanation': r['explanation']})
    if r['task'] == 'T2':
        cl = [(c, S if ok else 'contradicted', '' if ok else 'Automatic check did not find the correct value; review')
              for c, ok in zip(CORE, check_t2(r['explanation'], ev))]
        cl += T2_EXTRAS[rid]
    else:
        if rid not in claims:
            missing.append(rid); continue
        cl = claims[rid]
    for j, (c, lab, note) in enumerate(cl, start=1):
        item = f"{eid}-C{j:02d}"
        rows_c.append({'item_id': item, 'expl_id': eid, 'task': r['task'], 'claim': c,
                       'proposed_label': lab, 'proposed_note': note, 'final_label': lab, 'reviewer_note': ''})
        key.append({'item_id': item, 'expl_id': eid, 'run_id': rid, 'configuration': r['configuration']})
assert not missing, missing
ce, k = pd.DataFrame(rows_c), pd.DataFrame(key)
print(len(rows_e), 'explanations', len(ce), 'claims')
print(k.merge(ce, on='item_id').groupby(['configuration', 'proposed_label']).size().unstack(fill_value=0))
k.to_csv('Second_Model_Review_Key_DO_NOT_OPEN.csv', index=False)

wb = openpyxl.Workbook()
ws = wb.active; ws.title = 'Instructions'
for line in [
    'Review of the claims in the 102 new explanations (second model family and E2 with participant ID).',
    'Explanations are shown with anonymous IDs (M001-M102); the configuration and the model are hidden.',
    "Each row in 'Claims' is one atomic claim with a PROPOSED label (column E) and, where relevant, a note explaining it (column F).",
    "Column G 'final_label' is pre-filled with the proposed label. Check every claim against the evidence in 'Explanations' and change G where you disagree.",
    'Rows highlighted in orange have a non-supported proposal or a note: check these first and most carefully.',
    "Use column H 'reviewer_note' to record a reason whenever you change a label.",
    'Labels: supported / contradicted / unverifiable / ambiguous (same frozen protocol as the original study and the ablation runs).',
    'If a claim is missing or wrongly split, add a note in column H on the nearest row; do not insert or delete rows.',
    'Save as Second_Model_Claim_Review_DONE.xlsx when finished.']:
    ws.append([line])
ws.column_dimensions['A'].width = 140

wc = wb.create_sheet('Claims')
cols = ['item_id', 'expl_id', 'task', 'claim', 'proposed_label', 'proposed_note', 'final_label', 'reviewer_note']
wc.append(cols)
orange = PatternFill('solid', fgColor='FCE4D6')
for _, r in ce.iterrows():
    wc.append([r[c] for c in cols])
    if r['proposed_label'] != 'supported' or r['proposed_note']:
        for cell in wc[wc.max_row]:
            cell.fill = orange
for c, w in zip('ABCDEFGH', [12, 9, 6, 70, 14, 45, 14, 40]):
    wc.column_dimensions[c].width = w
for cell in wc[1]:
    cell.font = Font(bold=True)
for row in wc.iter_rows(min_row=2):
    row[3].alignment = row[5].alignment = Alignment(wrap_text=True, vertical='top')
dv = DataValidation(type='list', formula1='"supported,contradicted,unverifiable,ambiguous"', allow_blank=False)
wc.add_data_validation(dv); dv.add(f'G2:G{wc.max_row}')
wc.freeze_panes = 'A2'

we = wb.create_sheet('Explanations')
we.append(['expl_id', 'task', 'evidence', 'explanation'])
for r in sorted(rows_e, key=lambda x: x['expl_id']):
    we.append([r['expl_id'], r['task'], r['evidence'], r['explanation']])
for c, w in zip('ABCD', [9, 6, 60, 95]):
    we.column_dimensions[c].width = w
for row in we.iter_rows(min_row=2):
    for cell in row[2:]:
        cell.alignment = Alignment(wrap_text=True, vertical='top')
for cell in we[1]:
    cell.font = Font(bold=True)
we.freeze_panes = 'A2'
wb.save('Second_Model_Claim_Review.xlsx')
print('saved')
