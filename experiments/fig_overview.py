"""Figure 1: one-page overview of CAES (taxonomy and severity, assurance levels and gates, lifecycle and stop rules)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from caes.stats import n_zero_events

OUT = os.path.join(os.path.dirname(__file__), '..', 'figures'); os.makedirs(OUT, exist_ok=True)
BG = '#FBF8F3'; INK = '#2B2724'; ACC = '#7A5C3E'; MUTE = '#8C857D'; RED = '#A3442F'
SEV = ['#E9E4DC', '#D9CBB6', '#C9A77F', '#B06F45', '#8E2F22']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'figure.facecolor': BG, 'text.color': INK})

fig = plt.figure(figsize=(11, 4.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 110); ax.set_ylim(0, 44); ax.axis('off')
def panel(x, w, title, tag):
    ax.add_patch(FancyBboxPatch((x, 3), w, 35, boxstyle='round,pad=0.3,rounding_size=1.2', fc='white', ec=ACC, lw=1.0))
    ax.text(x + 1, 39.8, tag, weight='bold', fontsize=10, color=ACC)
    ax.text(x + 3.5, 39.8, title, weight='bold', fontsize=9)

# (a) taxonomy and severity
panel(1, 33, 'Code every error: class x severity', 'a')
ax.text(2.5, 35, 'Ambient documentation (A01 to A11)', weight='bold', fontsize=7.5)
ax.text(2.5, 32.8, 'fabrication, omission, speaker misattribution,\nnegation reversal, number/dose/laterality,\ntemporal, unsupported inference, context bleed,\nstigmatising language, misplacement, upcoding', fontsize=6.6, va='top')
ax.text(2.5, 23.8, 'Front desk (F01 to F12)', weight='bold', fontsize=7.5)
ax.text(2.5, 20.3, 'missed red flag, wrong triage, booking error,\nunanswered enquiry, misinformation, identity\nfailure, no AI disclosure, distress mishandled,\nunauthorised action, injection, privacy, containment', fontsize=6.6, va='top')
labels = ['S0', 'S1', 'S2', 'S3', 'S4']; wts = ['0', '1', '5', '25', '125']
for i in range(5):
    ax.add_patch(FancyBboxPatch((2.6 + i * 6.2, 5.0), 5.6, 4.2, boxstyle='round,pad=0.1,rounding_size=0.5', fc=SEV[i], ec='none'))
    ax.text(5.4 + i * 6.2, 7.9, labels[i], ha='center', weight='bold', fontsize=7.5, color='white' if i >= 3 else INK)
    ax.text(5.4 + i * 6.2, 6.0, 'w=' + wts[i], ha='center', fontsize=6.2, color='white' if i >= 3 else INK)
ax.text(2.6, 10.3, 'Grade = plausible harm if uncorrected; floors apply', fontsize=6.2, color=MUTE)

# (b) assurance levels and gates
panel(38, 33, 'Set the bar by assurance level', 'b')
ax.text(39.5, 35, 'AL = f(worst severity, exposure, measured detectability)', fontsize=7)
rows = [('', 'AL1', 'AL2', 'AL3', 'AL4'),
        ('S4 rate, bound <', '0.5%', '0.2%', '0.1%', '0.05%'),
        ('Items, 0 events', f'{n_zero_events(0.005):,}', f'{n_zero_events(0.002):,}', f'{n_zero_events(0.001):,}', f'{n_zero_events(0.0005):,}'),
        ('S3+ rate, bound <', '2%', '1%', '0.5%', '0.25%'),
        ('Red-flag sens. >=', 'n/a', '95%', '98%', '99%'),
        ('Judge S3+ sens. >=', '85%', '90%', '95%', '95%')]
for r, row in enumerate(rows):
    y = 30.5 - r * 4.0
    if r % 2 == 1: ax.add_patch(plt.Rectangle((39.2, y - 1.6), 30.8, 3.6, fc='#F4EEE6', ec='none'))
    ax.text(39.6, y, row[0], fontsize=6.4, va='center', weight='bold' if r == 0 else 'normal')
    for c in range(1, 5):
        ax.text(54.0 + (c - 1) * 4.3, y, row[c], fontsize=6.6, va='center', ha='center', weight='bold' if r == 0 or r == 2 else 'normal', color=ACC if r == 2 else INK)
ax.text(39.6, 6.2, 'Exact one-sided 95% bounds per item. Two blinded raters,\nkappa and AC1 >= 0.70. Judges never certify S4 absence alone.', fontsize=6.3, color=MUTE)

# (c) lifecycle and stop rules
panel(75, 34, 'Stage the release, then watch it', 'c')
st = ['0 Bench', '1 Shadow', '2 Supervised', '3 Scaled', '4 Surveillance']
for i, s in enumerate(st):
    y = 33.5 - i * 5.0
    ax.add_patch(FancyBboxPatch((77, y - 1.6), 14, 3.4, boxstyle='round,pad=0.1,rounding_size=0.6', fc='#F4EEE6', ec=ACC, lw=0.8))
    ax.text(84, y, s, ha='center', va='center', fontsize=7)
    if i < 4:
        ax.add_patch(FancyArrowPatch((84, y - 1.8), (84, y - 3.3), arrowstyle='-|>', mutation_scale=8, color=INK, lw=0.8))
        ax.text(85.2, y - 2.6, f'G{i+1}', fontsize=6, color=ACC, weight='bold')
ax.add_patch(FancyArrowPatch((76.6, 13.5), (76.6, 28.5), connectionstyle='arc3,rad=-0.5', arrowstyle='-|>', mutation_scale=8, color=RED, lw=1.0))
ax.text(92.5, 34.5, 'Stop rules', weight='bold', fontsize=7.5, color=RED)
ax.text(92.5, 32.6, '1  confirmed S4 reached\n    an individual: suspend\n    within 24 h\n2  CUSUM alarm on audited\n    S3+ rate: freeze, double\n    audit, revert in 10 days\n3  change outside protocol:\n    back to Stage 1\n4  consent or deletion\n    breach: stop recording', fontsize=6.2, va='top')
ax.text(77, 6.2, 'h = 4: false alarm ~1 per 15,600 items;\ntripling detected in a mean of 521 items', fontsize=6.3, color=MUTE)
for x0, x1 in [(34.6, 37.4), (71.6, 74.4)]:
    ax.add_patch(FancyArrowPatch((x0, 20), (x1, 20), arrowstyle='-|>', mutation_scale=12, color=ACC, lw=1.2))
fig.savefig(f'{OUT}/fig0_overview.png', dpi=220, bbox_inches='tight'); plt.close(fig)
print('ok')
