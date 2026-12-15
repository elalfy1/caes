import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from caes.stats import *

def test_rule_of_three_close_to_exact():
    assert n_zero_events(0.001) == 2995          # ln(0.05)/ln(0.999) rounded up
    assert abs(n_zero_events(0.01) - 300) <= 2

def test_newcombe_published_example():
    # Newcombe (1998), Stat Med 17:873, example 56/70 vs 48/80: interval 0.0524 to 0.3339
    d, lo, hi = newcombe_diff(56, 70, 48, 80)
    assert abs(lo - 0.0524) < 1e-3 and abs(hi - 0.3339) < 1e-3

def test_clopper_pearson_zero():
    lo, hi = clopper_pearson(0, 10)
    assert lo == 0 and abs(hi - 0.3085) < 1e-3

def test_bh():
    assert benjamini_hochberg([0.001, 0.02, 0.04, 0.5]) == [True, True, False, False]

def test_kappa_perfect():
    assert cohen_kappa([0, 1, 1, 0], [0, 1, 1, 0]) == 1.0
    assert weighted_kappa([0, 1, 2, 3], [0, 1, 2, 3], 4) == 1.0

def test_cusum_alarm():
    assert run_cusum([0] * 100 + [1] * 10, 0.005, 0.015, 3.0) is not None
