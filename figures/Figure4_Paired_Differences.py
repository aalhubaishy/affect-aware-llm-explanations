"""Figure 4 - case-level paired differences (E2 minus E1) with 95% CIs.

The values are the paired results in results/Table_3_Paired_Statistical_Results.csv
and results/Table_4_T1_T2_Robustness.csv (manuscript Tables 10 and 11).

Values are copied verbatim from the manuscript: paired-comparison table
(tab:paired_comparisons, all tasks) and the sensitivity table
(tab:individual_robustness, T1-T2). Nothing is recalculated or rounded.
UCR is omitted because it is the exact complement of EF.
Sized for the journal text width (13.6 cm); font sizes are final print sizes.
"""
import matplotlib as mpl
mpl.use('pgf')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

mpl.rcParams.update({
    'pgf.texsystem': 'xelatex', 'pgf.rcfonts': False,
    # TeX Gyre Heros is a metric- and design-compatible Helvetica clone, embedded in the PDF
    'pgf.preamble': r'\usepackage{fontspec}\setmainfont{TeX Gyre Heros}',
    'font.family': 'TeX Gyre Heros', 'font.size': 9,
    'axes.linewidth': 0.7, 'axes.labelsize': 9,
    'xtick.labelsize': 8, 'xtick.major.width': 0.7, 'xtick.major.size': 3, 'ytick.major.size': 0,
    'text.color': '#1F2328', 'axes.labelcolor': '#1F2328',
    'xtick.color': '#3E4651', 'ytick.color': '#1F2328',
})
MUTED, GRID, AXIS = '#5B6470', '#E6E8EB', '#7A838D'
C_ALL = '#285E8E'
MS, LW = 5.6, 1.4            # one marker size and one CI line width for every estimate

# (label, all tasks: mean, lo, hi, individual-level T1-T2: mean, lo, hi)
factual = [
    ('Numerical accuracy\n(strict)',            39.10, 19.05, 59.16,  45.14, 27.23, 63.05),
    ('Numerical accuracy\n(rounding-aware)',     3.85, -1.96,  9.66,   4.17, -2.15, 10.48),
    ('Explanation completeness\n(primary)',     -5.50, -13.33, 2.32, -10.42, -13.84, -6.99),
    ('Explanation completeness\n(substantive)',  7.10,  0.30, 13.91,   3.24, -0.79,  7.27),
    ('Evidence faithfulness',                    8.11,  5.05, 11.16,   8.68,  5.48, 11.88),
]
# (label, unit, mean, lo, hi, xlim, ticks) - all tasks only
textual = [
    ('Flesch Reading Ease',        'score points',  0.01,  -2.72,   2.74, (-5, 5),     [-4, -2, 0, 2, 4]),
    ('Flesch–Kincaid Grade Level', 'grade levels', -0.84,  -1.31,  -0.37, (-1.6, 0.7), [-1.5, -1, -0.5, 0, 0.5]),
    ('Word count',                 'words',       -36.21, -41.38, -31.03, (-50, 10),   [-40, -20, 0]),
]

MM = 1 / 25.4
W, H = 135.0, 128.0
fig = plt.figure(figsize=(W * MM, H * MM))
fy = lambda mm: mm / H          # figure fraction from millimetres above the bottom edge
fx = lambda mm: mm / W

def style(ax):
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS)
    ax.xaxis.grid(True, color=GRID, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.axvline(0, color=AXIS, linewidth=0.8, linestyle=(0, (3.5, 2.5)), zorder=1)

def estimate(ax, y, m, lo, hi, filled):
    ax.plot([lo, hi], [y, y], color=C_ALL, linewidth=LW, solid_capstyle='butt', zorder=3)
    ax.plot(m, y, 'o', ms=MS, mew=1.2, mec=C_ALL, mfc=C_ALL if filled else 'white', zorder=4)

def heading(x_mm, y_mm, letter, text):
    fig.text(fx(x_mm), fy(y_mm), rf'\textbf{{{letter}}}\enspace\textbf{{{text}}}', fontsize=10,
             ha='left', va='baseline')

# ---------------------------------------------------------------- legend (single, above panel a)
handles = [
    Line2D([0], [0], color=C_ALL, lw=LW, marker='o', ms=MS, mfc=C_ALL, mec=C_ALL, mew=1.2,
           label='All explanation tasks (T1–T4)'),
    Line2D([0], [0], color=C_ALL, lw=LW, marker='o', ms=MS, mfc='white', mec=C_ALL, mew=1.2,
           label='Individual-level tasks (T1–T2)'),
]
fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False,
           handlelength=2.2, columnspacing=2.4, handletextpad=0.6, borderaxespad=0.0, fontsize=9)

# ---------------------------------------------------------------- panel a
heading(0, H - 12.5, 'a', 'Factual quality and completeness')
ax = fig.add_axes([fx(44), fy(56), fx(W - 44 - 4), fy(H - 16 - 56)])
style(ax)
off = 0.19
for i, (lab, m, lo, hi, m2, lo2, hi2) in enumerate(factual):
    estimate(ax, i - off, m, lo, hi, True)
    estimate(ax, i + off, m2, lo2, hi2, False)
ax.set_yticks(range(len(factual)))
ax.set_yticklabels([f[0] for f in factual], fontsize=9, linespacing=1.15)
ax.tick_params(axis='y', pad=6)
ax.set_ylim(len(factual) - 0.02, -0.6)
ax.set_xlim(-20, 70)
ax.set_xticks(range(-20, 71, 10))
ax.set_xticklabels([f'{t}'.replace('-', '−') for t in range(-20, 71, 10)])
ax.set_xlabel('Mean paired difference, E2 − E1 (percentage points)', labelpad=5)
# direction cue: in the empty band below the last row, clear of data and axis labels
yb = len(factual) - 0.3
ax.text(-1.6, yb, '← Favors E1', ha='right', va='center', fontsize=8, color=MUTED)
ax.text(1.6, yb, 'Favors E2 →', ha='left', va='center', fontsize=8, color=MUTED)

# ---------------------------------------------------------------- panel b
heading(0, 37, 'b', 'Readability and length')
gap = 9.0
bw = (W - 3 - 2 * gap) / 3
for r, (lab, unit, m, lo, hi, xl, ticks) in enumerate(textual):
    bx = fig.add_axes([fx(r * (bw + gap)), fy(13), fx(bw), fy(15)])
    style(bx)
    estimate(bx, 0, m, lo, hi, True)
    bx.set_ylim(-0.7, 0.7)
    bx.set_yticks([])
    bx.set_xlim(*xl)
    bx.set_xticks(ticks)
    bx.set_xticklabels([f'{t:g}'.replace('-', '−') for t in ticks])
    bx.set_title(lab, fontsize=9, loc='left', pad=5)
    bx.set_xlabel(f'E2 − E1 ({unit})', fontsize=8.5, labelpad=4)

fig.savefig(str(__import__('pathlib').Path(__file__).resolve().parent / 'Figure4_Paired_Differences.pdf'), bbox_inches='tight', pad_inches=0.04)
