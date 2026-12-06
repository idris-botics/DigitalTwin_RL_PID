import math

import pytest

from models.motors import load_base_config
from tuning import benchmark, fit_universal, published, universal, universal_eval, zoo
from tuning.universal import DEFAULT, UniversalParams, clip, universal_gains


def case(seed=2500, family="ratio1"):
    base = load_base_config()
    m = zoo.make_motor(seed)
    cfg = zoo.cfg_from_truth(m, base)
    load = benchmark.make_gravity_load(cfg, 2.0) if family == "gravity2" else benchmark.make_load(m, float(family.replace("ratio", "")))
    return cfg, load, benchmark.linear_plant(cfg, load)


def test_default_parameters_are_the_analytic_stage():
    cfg, load, lp = case()
    assert universal_gains(lp, load, DEFAULT) == pytest.approx(published.pole_placement_design(lp, load))


def test_integral_action_only_for_loads_with_a_constant_disturbance():
    p = UniversalParams(ki_ratio=0.1)
    _, free, lp_free = case(family="ratio1")
    _, grav, lp_grav = case(family="gravity2")
    assert universal_gains(lp_free, free, p)[1] == 0.0
    kp, ki, _ = universal_gains(lp_grav, grav, p)
    assert ki > 0.0 and ki < kp * 1e3


def test_parameters_are_clipped_to_the_safety_floors():
    c = clip(UniversalParams(settle_frac=0.0001, zeta=9.0, min_pm_deg=5.0, min_gm_db=0.5, ki_ratio=5.0))
    assert (c.min_pm_deg, c.min_gm_db) == (35.0, 4.0) and c.zeta == 1.5 and c.settle_frac == 0.05 and c.ki_ratio == 0.5


def test_missing_parameter_file_gives_the_default(tmp_path):
    params, prov = universal.load_fitted(tmp_path / "nope.json")
    assert params == DEFAULT and prov == {}


def test_fitted_parameters_respect_their_bounds_and_carry_provenance():
    params, prov = universal.load_fitted()
    v = params.as_vector()
    for x, key in zip(v, ("settle_frac", "zeta", "min_pm_deg", "min_gm_db", "ki_ratio")):
        lo, hi = universal.BOUNDS[key]
        assert lo - 1e-9 <= x <= hi + 1e-9, key
    if prov:                                              # a fitted file must say which motors it was fitted on, and never the held-out range
        assert prov["train_seeds"][1] < fit_universal.TEST_MIN_SEED


def test_fit_refuses_the_held_out_motors():
    with pytest.raises(SystemExit):
        fit_universal.main(["--first-seed", "3000", "--n", "5", "--out", "x.json"])


def test_gains_are_stable_on_the_true_plant_for_all_families():
    for fam in benchmark.FAMILIES:
        cfg, load, lp = case(2501, fam)
        g = universal_gains(lp, load, universal.load_fitted()[0])
        assert all(math.isfinite(x) for x in g) and g[0] > 0 and lp.margins(*g, n=3000)["stable"], fam


def test_robust_share_is_a_fraction():
    cfg, load, lp = case(2502, "ratio1")
    g = universal_gains(lp, load, universal.load_fitted()[0])
    r = universal_eval.robust_share(cfg, load, g)
    assert 0.0 <= r <= 1.0


def test_render_produces_the_three_primary_rows_and_the_descriptive_table():
    rows = []
    for seed in range(8):
        for fam in benchmark.FAMILIES:
            for m, c in (("universal", 3.0), ("pole_placement_design", 5.0 + seed * 0.1), ("tyreus_luyben", 6.0 + seed * 0.1)):
                rows.append(dict(seed=seed, family=fam, information="datasheet", method=m, applied=1, cost=c + 0.01 * seed, meets=1, robust=1.0))
    md = universal_eval.render(rows, "tyreus_luyben", dict(cases=32, motors=8, first_seed=3000))
    assert md.count("| free-inertia loads |") == 2 and md.count("| gravity arm |") == 1
    assert "Holm p (over 3)" in md and "robust share" in md
