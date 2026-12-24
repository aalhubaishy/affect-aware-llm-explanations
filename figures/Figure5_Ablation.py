"""Figure 5 - component ablation: case-level paired differences with 95% CIs.

Reads results/Ablation_T0_Per_Explanation.csv (evidence faithfulness) and
results/Ablation_T0_Completeness_Per_Explanation.csv plus
evaluation/completeness/Explanation_Level_Completeness.csv (completeness).
Usage: python Figure5_Ablation.py <repository root>
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

for f in ['texgyreheros-regular.otf', 'texgyreheros-bold.otf']:
    fm.fontManager.addfont('/usr/share/texmf/fonts/opentype/public/tex-gyre/' + f)
mpl.use('pgf')
mpl.rcParams.update({'pgf.texsystem': 'xelatex', 'pgf.rcfonts': False,
                     'pgf.preamble': r'\usepackage{fontspec}\setmainfont{TeX Gyre Heros}',
                     'font.family': 'TeX Gyre Heros', 'font.size': 8, 'axes.linewidth': 0.6,
                     'text.color': '#1F2328', 'xtick.color': '#5B6470', 'ytick.color': '#1F2328'})

R = Path(__file__).resolve().parents[1]  # repository root
ef = pd.read_csv(R / 'results/Ablation_T0_Per_Explanation.csv')
ec_new = pd.read_csv(R / 'results/Ablation_T0_Completeness_Per_Explanation.csv')
ec_old = pd.read_csv(R / 'evaluation/completeness/Explanation_Level_Completeness.csv')
ec = pd.concat([ec_old, ec_new])[['configuration', 'case_id', 'substantive_completeness_pct']]
ef_case = ef.groupby(['case_id', 'configuration']).EF.mean().unstack()
ec_case = ec.groupby(['case_id', 'configuration']).substantive_completeness_pct.mean().unstack()

contrasts = [('E1R', 'E1', 'E1R − E1\ngrounding rules alone'),
             ('E2', 'E1R', 'E2 − E1R\nstructured output, given rules'),
             ('E2', 'E1', 'E2 − E1\nfull configuration')]
panels = [(ef_case, 'Evidence faithfulness'), (ec_case, 'Substantive completeness')]
MM = 1 / 25.4
fig, axes = plt.subplots(1, 2, figsize=(135 * MM, 52 * MM), sharey=True)
C = '#285E8E'
for ax, (tab, title) in zip(axes, panels):
    for i, (a, b, lab) in enumerate(contrasts):
        d = (tab[a] - tab[b]).dropna().values
        m = d.mean()
        lo, hi = stats.t.interval(0.95, len(d) - 1, loc=m, scale=stats.sem(d))
        ax.plot([lo, hi], [i, i], color=C, lw=1.4, solid_capstyle='butt', zorder=3)
        ax.plot(m, i, 'o', ms=5.2, color=C, zorder=4)
        ax.text(hi + 0.4, i - 0.22, f'{m:+.1f}', fontsize=7.2, color='#1F2328', va='center')
    ax.axvline(0, color='#7A838D', lw=0.8, ls=(0, (3.5, 2.5)))
    ax.set_title(title, fontsize=8.5, loc='left', fontweight='bold')
    ax.set_xlabel('Mean paired difference (pp)', fontsize=7.5)
    ax.xaxis.grid(True, color='#E6E8EB', lw=0.5, zorder=0)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis='y', length=0)
axes[0].set_yticks(range(3))
axes[0].set_yticklabels([c[2] for c in contrasts], fontsize=7.4)
axes[0].invert_yaxis()
fig.subplots_adjust(left=0.27, right=0.97, top=0.88, bottom=0.2, wspace=0.12)
fig.savefig(str(__import__('pathlib').Path(__file__).resolve().parent / 'Figure5_Ablation.pdf'), bbox_inches='tight', pad_inches=0.04)
