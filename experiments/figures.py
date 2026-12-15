import json, os, math, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from caes.stats import n_zero_events, n_for_bound
OUT = os.path.join(os.path.dirname(__file__), '..', 'figures'); os.makedirs(OUT, exist_ok=True)
BG = '#FBF8F3'; INK = '#2B2724'; ACC = '#7A5C3E'; MUTE = '#8C857D'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.facecolor': BG, 'figure.facecolor': BG, 'text.color': INK, 'axes.edgecolor': MUTE, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK})

# Figure 1: lifecycle
fig, ax = plt.subplots(figsize=(10, 4.6)); ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis('off')
stages = [('Stage 0\nBench', 'Synthetic + consented\nscenario suites,\nred team, fault\ninjection'),
          ('Stage 1\nShadow', 'Runs on live input;\noutput hidden from\ncare; compared with\nhuman work'),
          ('Stage 2\nSupervised live', 'Every output reviewed\nbefore use; 1 to 3\nsites; seeded\nred-flag probes'),
          ('Stage 3\nScaled live', 'Stratified audit\nsampling; validated\njudges triage\nhuman review'),
          ('Stage 4\nSurveillance', 'CUSUM stop rules,\nincident reports,\nconsent and deletion\naudits, public card')]
xs = [1, 21, 41, 61, 81]; W = 15.5
for i, (t, d) in enumerate(stages):
    ax.add_patch(FancyBboxPatch((xs[i], 18), W, 24, boxstyle='round,pad=0.4,rounding_size=1.5', fc='white', ec=ACC, lw=1.2))
    ax.text(xs[i] + W/2, 38.5, t, ha='center', va='center', weight='bold', fontsize=9)
    ax.text(xs[i] + W/2, 26.5, d, ha='center', va='center', fontsize=7.6, color=INK)
    if i < 4:
        ax.add_patch(FancyArrowPatch((xs[i] + W + 0.6, 30), (xs[i + 1] - 0.6, 30), arrowstyle='-|>', mutation_scale=12, color=INK))
        ax.text((xs[i] + W + xs[i + 1]) / 2, 32.2, f'G{i+1}', ha='center', fontsize=8, weight='bold', color=ACC)
ax.add_patch(FancyArrowPatch((88.75, 17.4), (28.75, 17.4), connectionstyle='arc3,rad=-0.18', arrowstyle='-|>', mutation_scale=12, color='#A3442F', lw=1.2))
ax.text(58, 6.0, 'Stop rule fires, S4 incident, or model change outside the change protocol: suspend and return to Stage 1', ha='center', fontsize=8, color='#A3442F')
ax.text(50, 47.5, 'CAES lifecycle: each gate (G1 to G4) has pre-registered, assurance-level-specific pass criteria', ha='center', fontsize=10, weight='bold')
ax.text(50, 1.0, 'First line: product and clinical operations.  Second line: independent clinical safety and model risk (can stop release).  Third line: external audit.', ha='center', fontsize=7.4, color=MUTE)
fig.savefig(f'{OUT}/fig1_lifecycle.png', dpi=220, bbox_inches='tight'); plt.close(fig)

# Figure 2: items needed to bound a severe-error rate
fig, ax = plt.subplots(figsize=(6.2, 3.8))
rates = [0.02, 0.01, 0.005, 0.002, 0.001, 0.0005, 0.0002]
for k, ls in [(0, '-'), (1, '--'), (2, ':')]:
    ns = [n_zero_events(r) if k == 0 else n_for_bound(r, k) for r in rates]
    ax.plot([r * 100 for r in rates], ns, ls, color=INK if k == 0 else ACC, marker='o', ms=3, label=f'{k} severe errors observed')
ax.set_xscale('log'); ax.set_yscale('log'); ax.invert_xaxis()
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
ticks=[r*100 for r in rates]; ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_major_formatter(FixedFormatter([f'{t:g}' for t in ticks])); ax.xaxis.set_minor_locator(NullLocator())
yt=[200,500,1000,2000,5000,10000,20000]; ax.yaxis.set_major_locator(FixedLocator(yt)); ax.yaxis.set_major_formatter(FixedFormatter([f'{t:,}' for t in yt])); ax.yaxis.set_minor_locator(NullLocator())
ax.set_xlabel('Severe-error rate to rule out (%, exact one-sided 95% upper bound)')
ax.set_ylabel('Items that must be independently reviewed')
ax.grid(True, which='both', color='#E6E0D8', lw=0.6); ax.legend(frameon=False)
ax.set_title('Rare harms need large audited samples (independent items)', fontsize=9.5)
fig.savefig(f'{OUT}/fig2_sample_size.png', dpi=220, bbox_inches='tight'); plt.close(fig)
print('figures written')
