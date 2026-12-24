"""Figure 3 - claim-weighted evidence faithfulness by task and configuration.

Counts are taken from the manuscript (eligible claims: Table 6; non-supported
E1 claims by task: Section 5.3) and, for the ablation E1R, from
evaluation/ablation_runs (results/Ablation_T0_*). Percentages are
computed here, not typed in.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

import glob
for f in ['texgyreheros-regular.otf', 'texgyreheros-bold.otf', 'texgyreheros-italic.otf']:
    # TeX Gyre Heros ships with TeX Live; register it if found
    for path in glob.glob('/usr/share/**/' + f, recursive=True) + glob.glob('/usr/local/texlive/**/' + f, recursive=True):
        fm.fontManager.addfont(path)
        break

mpl.use('pgf')
mpl.rcParams.update({
    'pgf.texsystem': 'xelatex', 'pgf.rcfonts': False,
    'pgf.preamble': r'\usepackage{fontspec}\setmainfont{TeX Gyre Heros}',
    'font.family': 'TeX Gyre Heros', 'font.size': 7, 'axes.linewidth': 0.6,
    'xtick.major.width': 0.6, 'ytick.major.width': 0, 'xtick.major.size': 2.5,
    'pdf.fonttype': 42, 'svg.fonttype': 'none',
    'text.color': '#1F2328', 'axes.labelcolor': '#1F2328',
    'xtick.color': '#5B6470', 'ytick.color': '#1F2328',
})

tasks = ['T1', 'T2', 'T3', 'T4']
task_desc = ['Individual priorities', 'Affect and consistency', 'Group priorities', 'Subgroup differences']
eligible = {'E0': [65, 72, 9, 15], 'E1': [230, 261, 37, 27], 'E1R': [222, 250, 42, 33], 'E2': [149, 216, 53, 32]}
unsupported = {'E0': [0, 0, 0, 0], 'E1': [14, 35, 1, 0], 'E1R': [2, 8, 1, 4], 'E2': [0, 0, 0, 0]}
configs = [('E0', 'E0  Template baseline', '#8D99A6'),
           ('E1', 'E1  Standard LLM', '#D9822B'),
           ('E1R', 'E1R  E2 rules, free text', '#7FA7C9'),
           ('E2', 'E2  Evidence-grounded LLM', '#285E8E')]

# sanity checks against the manuscript totals
assert sum(eligible['E0']) == 161 and sum(eligible['E1']) == 555 and sum(eligible['E2']) == 450
assert sum(eligible['E1']) - sum(unsupported['E1']) == 505
assert sum(eligible['E1R']) == 547 and sum(eligible['E1R']) - sum(unsupported['E1R']) == 532

MM = 1 / 25.4
fig, ax = plt.subplots(figsize=(135.2 * MM, 92 * MM))
bar_h, step, group_gap = 0.26, 0.29, 0.42

yticks = []
for ti, t in enumerate(tasks):
    base = ti * (4 * step + group_gap)
    yticks.append(base + 1.5 * step)
    for ci, (c, label, col) in enumerate(configs):
        y = base + ci * step
        n = eligible[c][ti]
        sup = n - unsupported[c][ti]
        pct = 100 * sup / n
        ax.barh(y, pct, height=bar_h, color=col, edgecolor='none', label=label if ti == 0 else None, zorder=2)
        pct_txt = '100' if sup == n else f'{pct:.1f}'
        txt_col = '#1F2328' if c in ('E0', 'E1R') else 'white'
        ax.text(pct - 1.2, y, f'{pct_txt}%', ha='right', va='center', color=txt_col,
                fontsize=6.6, fontweight='bold', zorder=3)

ax.set_yticks(yticks)
ax.set_yticklabels([f'{t}\n' for t in tasks], fontweight='bold', fontsize=7.4)
for t, d, y in zip(tasks, task_desc, yticks):
    ax.text(-0.012, y + 0.22, d, transform=ax.get_yaxis_transform(), ha='right', va='center',
            fontsize=6.4, color='#5B6470')
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xticks(range(0, 101, 20))
ax.set_xlabel('Evidence faithfulness (% of eligible factual claims supported)', labelpad=4)
ax.xaxis.grid(True, color='#E3E6EA', linewidth=0.5, zorder=0)
for side in ('top', 'right', 'left'):
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#7A838D')
ax.tick_params(axis='y', length=0, pad=4)

leg = ax.legend(loc='lower left', bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False,
                handlelength=1.1, handleheight=0.9, columnspacing=1.1, handletextpad=0.5, borderaxespad=0.6)

fig.subplots_adjust(left=0.175, right=0.975, top=0.86, bottom=0.11)
fig.savefig(str(__import__('pathlib').Path(__file__).resolve().parent / 'Figure3_EF_by_Task.pdf'), bbox_inches='tight', pad_inches=0.04)
print({c: [round(100 * (e - u) / e, 2) for e, u in zip(eligible[c], unsupported[c])] for c in eligible})
