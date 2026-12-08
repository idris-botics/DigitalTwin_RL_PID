import numpy as np
import pytest

from simulation import many_seeds


def test_wilson_interval_matches_known_values():
    lo, hi = many_seeds.wilson(15, 20)
    assert lo == pytest.approx(0.5313, abs=1e-3) and hi == pytest.approx(0.8872, abs=1e-3)
    assert many_seeds.wilson(0, 20)[0] == 0.0 and many_seeds.wilson(20, 20)[1] == 1.0


def test_thresholds_are_the_ones_where_the_interval_leaves_one_half():
    assert many_seeds.wilson(many_seeds.RELIABLE_MIN, 20)[0] > 0.5 > many_seeds.wilson(many_seeds.RELIABLE_MIN - 1, 20)[0]
    assert many_seeds.wilson(many_seeds.RARE_MAX, 20)[1] < 0.5 < many_seeds.wilson(many_seeds.RARE_MAX + 1, 20)[1]
    assert "RELIABLY" in many_seeds.verdict(15, 20) and "RARELY" in many_seeds.verdict(5, 20) and "SOMETIMES" in many_seeds.verdict(10, 20)
    assert "no pre-specified verdict" in many_seeds.verdict(3, 7)


def test_holm_adjustment_is_monotone_and_capped():
    adj = many_seeds.holm_adjust([0.01, 0.04, 0.03, 0.9])
    assert adj == pytest.approx([0.04, 0.09, 0.09, 0.9])
    assert all(0 <= x <= 1 for x in adj)


def _rows(returns, margin=2.0):
    return {s: dict(ret=str(r), margin=str(margin)) for s, r in enumerate(returns)}


def test_analysis_counts_successes_and_groups():
    rng = np.random.default_rng(0)
    n_sc = 60
    base = rng.normal(-6.0, 0.5, n_sc)
    shared = _rows(base)
    seed_rows = {"best_constant": shared}
    ext_rows = {"best_constant": shared, "best_constant_ext": _rows(base), "scenario_fit": _rows(base + 0.2)}
    val = {}
    for k in range(10, 30):
        gain = 0.05 if k % 2 == 0 else -0.05                 # even seeds beat the constant by 0.05 in every scenario, odd seeds are 0.05 below
        seed_rows[f"ppo_s{k}"] = _rows(base + gain + rng.normal(0, 0.005, n_sc))
        val[f"ppo_s{k}"] = float(gain + 0.001 * k)
    r = many_seeds.analyse(seed_rows, ext_rows, val)
    assert (r["k"], r["n"]) == (10, 20)
    assert r["verdict"].endswith("SOMETIMES yields a policy above the well-tuned constant on this plant")
    assert r["k_rule"] == 0                                   # the rule is 0.2 better than the constant in this toy set
    assert len(r["groups"]) == 4 and all(g["picked"].endswith(("0", "2", "4", "6", "8")) for g in r["groups"])
    assert sum(g["success"] for g in r["groups"]) == 4         # validation picks an even seed in each group
    assert r["rho_val_vs_test"] > 0.5                  # two tiers of seeds with noise inside each tier
    md = many_seeds.render(r)
    assert "**Primary: 10 of 20 seeds succeed**" in md and "SOMETIMES" in md


def test_unpaired_runs_are_refused():
    shared = _rows([1.0, 2.0, 3.0])
    other = _rows([1.0, 2.0, 3.5])
    with pytest.raises(ValueError):
        many_seeds.analyse({"best_constant": other, "ppo_s10": shared}, {"best_constant": shared, "best_constant_ext": shared, "scenario_fit": shared}, {})
