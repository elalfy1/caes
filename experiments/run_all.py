"""Reproduce every number in the CAES paper's Results section.

All inputs are stated assumptions, not observed data from any deployment.
Run: python experiments/run_all.py   (writes results/*.md and results/*.csv)
"""
import csv, json, math, os, random, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from caes.stats import (n_zero_events, n_for_bound, n_sensitivity, design_effect,
                        upper_bound_one_sided, simulate_run_length, ppi_mean, wilson,
                        lower_bound_one_sided)

OUT = os.path.join(os.path.dirname(__file__), '..', 'results'); os.makedirs(OUT, exist_ok=True)
SEED = 20261129
res = {}

# E1. Sample size to bound a severe-error rate (exact, one-sided 95%).
rows = []
for target in [0.01, 0.005, 0.002, 0.001, 0.0005]:
    n0 = n_zero_events(target); n1 = n_for_bound(target, 1); n2 = n_for_bound(target, 2)
    deff = design_effect(20, 0.05)
    rows.append(dict(target=target, rule_of_three=round(3/target), exact_0=n0, exact_1=n1, exact_2=n2,
                     deff_m20_icc005=round(deff, 2), clustered_exact_0=math.ceil(n0*deff)))
with open(f'{OUT}/e1_sample_size.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
res['e1'] = rows

# E2. Seeded red-flag and judge-validation set sizes (exact lower bound on sensitivity).
rows = []
for lt in [0.90, 0.95, 0.98, 0.99]:
    rows.append(dict(lower_target=lt, n_0_miss=n_sensitivity(lt, 0), n_1_miss=n_sensitivity(lt, 1), n_2_miss=n_sensitivity(lt, 2)))
with open(f'{OUT}/e2_sensitivity_n.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
res['e2'] = rows

# E3. Bernoulli CUSUM operating characteristics for the S3+ error rate in audited samples.
# Assumed in-control rate p0 = 0.5%, out-of-control p1 = 1.5% (tripling). Units: audited items.
p0, p1 = 0.005, 0.015
rows = []
for h in [3.0, 4.0, 5.0]:
    rl0 = simulate_run_length(p0, p0, p1, h, reps=2000, cap=400000, seed=SEED)
    rl1 = simulate_run_length(p1, p0, p1, h, reps=2000, cap=400000, seed=SEED+1)
    rl2 = simulate_run_length(0.010, p0, p1, h, reps=2000, cap=400000, seed=SEED+2)
    rows.append(dict(h=h, arl0_items=round(statistics.mean(rl0)), arl1_items_p015=round(statistics.mean(rl1)),
                     median_rl1_p015=int(statistics.median(rl1)), arl_items_p010=round(statistics.mean(rl2)),
                     weeks0_at_250_per_week=round(statistics.mean(rl0)/250, 1),
                     weeks1_at_250_per_week=round(statistics.mean(rl1)/250, 1)))
with open(f'{OUT}/e3_cusum.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
res['e3'] = rows

# E4. Prediction-powered inference versus human-only labelling, synthetic simulation.
# Truth: per-note S2+ error indicator with rate 4%. Judge: sensitivity 0.85, specificity 0.97 (assumed).
rng = random.Random(SEED)
def sim(n_h, N_j, reps=1000, p=0.04, se=0.85, sp=0.97):
    widths_h, widths_p, cover_h, cover_p = [], [], 0, 0
    for _ in range(reps):
        def draw(k):
            ys = [1 if rng.random() < p else 0 for _ in range(k)]
            fs = [(1 if rng.random() < se else 0) if y else (1 if rng.random() > sp else 0) for y in ys]
            return ys, fs
        yl, fl = draw(n_h); _, fu = draw(N_j)
        lo, hi = wilson(sum(yl), n_h); widths_h.append(hi-lo); cover_h += lo <= p <= hi
        est, lo2, hi2 = ppi_mean(yl, fl, fu); widths_p.append(hi2-lo2); cover_p += lo2 <= p <= hi2
    return dict(n_human=n_h, n_judge=N_j, width_human_only=round(statistics.mean(widths_h), 4),
                width_ppi=round(statistics.mean(widths_p), 4), coverage_human=round(cover_h/reps, 3),
                coverage_ppi=round(cover_p/reps, 3), width_ratio=round(statistics.mean(widths_p)/statistics.mean(widths_h), 2))
rows = [sim(500, 20000), sim(1000, 20000), sim(2000, 50000)]
for se_, sp_ in [(0.95, 0.99), (0.98, 0.995)]:
    r = sim(500, 20000, se=se_, sp=sp_); r['judge_se'] = se_; r['judge_sp'] = sp_; rows.append(r)
for r in rows[:3]: r['judge_se'] = 0.85; r['judge_sp'] = 0.97
with open(f'{OUT}/e4_ppi.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
res['e4'] = rows

# E5. Why a harm-weighted mean alone is unsafe: two systems with equal weighted score.
weights = {1: 1, 2: 5, 3: 25, 4: 125}
A = {1: 400, 2: 40, 3: 4, 4: 0}   # per 10,000 notes
B = {1: 150, 2: 30, 3: 4, 4: 1}
hw = lambda d: sum(weights[k]*v for k, v in d.items())/10000
res['e5'] = dict(weights=weights, A=A, B=B, hwer_A=hw(A), hwer_B=hw(B))

json.dump(res, open(f'{OUT}/all_results.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
