import math

import pytest

from models.motors import load_base_config
from tuning import analytic, benchmark, published, zoo
from tuning.linear import LinearPlant


def plant(a=10.0, b=400.0, N=1.0, c=0.0, delay=0.0015):
    """K' = b/(N a) = 40 rad/s per V, tau = 0.1 s, delay 1.5 ms."""
    return LinearPlant(b=b, a=a, c=c, N=N, tau_f=0.01, dt=0.001, delay_steps=delay / 0.001, V_max=12.0, lsb_rad=1e-3)


def test_integrating_parameters():
    r, tau, theta, big_l = published.integrating_parameters(plant())
    assert (r, tau, theta) == pytest.approx((40.0, 0.1, 0.0015))
    assert big_l == pytest.approx(0.1015)
    with pytest.raises(ValueError):
        published.integrating_parameters(plant(c=50.0))                 # gravity stiffness: not an integrating plant


def test_zn_reaction_curve_matches_the_hand_calculation():
    kp, ki, kd = published.zn_reaction_curve(plant())
    big_l = 0.1015
    assert kp == pytest.approx(1.2 / (40.0 * big_l))
    assert ki == pytest.approx(kp / (2 * big_l))
    assert kd == pytest.approx(kp * 0.5 * big_l)


def test_cohen_coon_integrating_limit_matches_the_hand_calculation():
    kp, ki, kd = published.cohen_coon_integrating(plant())
    big_l = 0.1015
    assert kp == pytest.approx(4.0 / (3.0 * 40.0 * big_l))
    assert ki == pytest.approx(kp / (32 * big_l / 13))
    assert kd == pytest.approx(kp * 4 * big_l / 11)


def test_simc_series_to_parallel_conversion():
    p = plant()
    kp, ki, kd = published.simc(p, tau_c=0.01)
    kc, ti, td = 1.0 / (40.0 * (0.01 + 0.0015)), 4 * (0.01 + 0.0015), 0.1
    assert (kp, ki, kd) == pytest.approx((kc * (1 + td / ti), kc / ti, kc * td))
    # a larger tau_c is always a gentler controller
    assert published.simc(p, 0.1)[0] < kp


def test_closed_loop_zn_rules_use_the_ultimate_point_of_the_delayed_loop():
    p = plant()
    ku, tu = analytic.ultimate_gain(p)
    assert p.is_stable(0.99 * ku, 0, 0) and not p.is_stable(1.01 * ku, 0, 0)
    assert published.zn_closed_loop(p) == pytest.approx(analytic.ziegler_nichols(p))      # same rule as the repository's ZN
    assert published.tyreus_luyben(p) == pytest.approx((ku / 2.2, ku / 2.2 / (2.2 * tu), ku / 2.2 * tu / 6.3))
    assert published.zn_no_overshoot(p)[0] < published.zn_some_overshoot(p)[0] < published.zn_closed_loop(p)[0]


def test_every_method_gives_finite_positive_gains_on_zoo_motors():
    base = load_base_config()
    for seed in (2000, 2001, 2002):
        m = zoo.make_motor(seed)
        cfg = zoo.cfg_from_truth(m, base)
        for ratio in benchmark.RATIOS:
            load = benchmark.make_load(m, ratio)
            lp = benchmark.linear_plant(cfg, load)
            for name in published.ALL:
                g = published.gains_for(name, lp, load)
                assert all(math.isfinite(x) and x >= 0.0 for x in g) and g[0] > 0.0, (seed, ratio, name, g)


def test_load_inertia_ratio_is_what_it_says():
    base = load_base_config()
    m = zoo.make_motor(2003)
    cfg = zoo.cfg_from_truth(m, base)
    bare = benchmark.linear_plant(cfg, benchmark.make_load(m, 0.0))
    loaded = benchmark.linear_plant(cfg, benchmark.make_load(m, 4.0))
    # J = Jm (1 + ratio): b = Kt/(R J) falls by exactly the factor 1 + ratio
    assert bare.b / loaded.b == pytest.approx(5.0, rel=1e-6)


def test_wilson_and_summary_counts():
    lo, hi = benchmark.wilson(8, 10)
    assert lo < 0.8 < hi
    rows = [dict(information="true", method="simc_tight", applied=1, stable=1, meets=m, noise_ok=1, cost=1.0 + i, ref_cost=1.0, attainable=1, overshoot=2.0, peak_i=3.0)
            for i, m in enumerate([1, 1, 0, 1])]
    s = benchmark.summarise(rows)[0]
    assert (s["n"], s["meets"], s["median_cost"], s["median_ratio"]) == (4, 0.75, 2.5, 2.5)


def test_one_case_runs_end_to_end():
    base = load_base_config()
    m = zoo.make_motor(2004)
    cfg = zoo.cfg_from_truth(m, base)
    rows = benchmark.run_case(cfg, None, benchmark.make_load(m, 1.0), with_reference=True)
    assert {r["method"] for r in rows} == set(published.ALL)
    assert all(r["information"] == "true" for r in rows)
    assert math.isfinite(rows[0]["ref_cost"]) and all(r["applied"] in (0, 1) for r in rows)


def test_paired_comparison_orders_and_adjusts():
    rows = []
    for seed in range(12):
        for name, extra in (("pole_placement_design", 0.0), ("simc_tight", 1.0 + 0.01 * seed), ("tyreus_luyben", 0.0)):
            rows.append(dict(seed=seed, ratio=0.0, information="datasheet", method=name, applied=1, cost=5.0 + extra + (0.001 * seed if name == "tyreus_luyben" else 0.0)))
    res = {r["method"]: r for r in benchmark.paired_against(rows)}
    assert res["simc_tight"]["median"] > 1.0 and res["simc_tight"]["lo"] > 0.0 and res["simc_tight"]["share_costlier"] == 1.0
    assert res["simc_tight"]["p_holm"] >= res["simc_tight"]["p"]
    assert abs(res["tyreus_luyben"]["median"]) < 0.01
    assert benchmark.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
