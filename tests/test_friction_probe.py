import csv
import math

import numpy as np
import pytest

from tuning import benchmark, friction_probe as fp


def case(seed=1003):
    return next(c for c in benchmark.universal_cases(seed, 1, families=("ratio1",)))


def test_probe_state_machine_ramps_stops_at_onset_and_respects_direction_and_cap():
    p = fp.FrictionProbe(0.001, 12.0, 0.04, direction=-1)
    out = [p(0.0) for _ in range(300)]
    assert out[:199] == [0.0] * 199 and out[250] < 0.0 and abs(out[250]) == pytest.approx(0.02 * 12.0 * 0.05, rel=0.05)
    p2 = fp.FrictionProbe(0.001, 12.0, 0.04)
    v = [p2(0.0) for _ in range(30000)]
    assert max(v) <= 0.4 * 12.0 + 1e-9 and v[-1] == 0.0 and p2.breakaway_V is None       # never moved: stops at the cap
    p3 = fp.FrictionProbe(0.001, 12.0, 0.04)
    [p3(0.0) for _ in range(1000)]
    assert p3.phase == "up"
    [p3(math.radians(1.0)) for _ in range(30)]                                              # the angle moved by 1 degree
    assert p3.phase == "done" and p3.breakaway_V == pytest.approx(0.02 * 12.0 * 0.8, rel=0.1) and p3(0.0) == 0.0


def test_onset_threshold_is_at_least_three_counts():
    assert fp.onset_deg(0.04) == pytest.approx(0.12) and fp.onset_deg(0.5) == pytest.approx(1.5) and fp.onset_deg(0.001) == 0.1


def test_analysis_recovers_the_breakaway_share_in_the_twin_in_both_directions_and_flags_no_motion():
    seed, fam, true_cfg, est_cfg, load = case()
    vr, cpd = true_cfg["supply"]["V_rated"], 360.0 / true_cfg["encoder"]["output_cpr"]
    for d in (1, -1):
        e = fp.analyze(*fp.run_in_twin(true_cfg, load, 0.10, 1.5, d, seed), vr, cpd)
        assert e.found and e.breakaway_share == pytest.approx(0.15, rel=0.1) and e.travel_deg < 10.0
    e = fp.analyze(*fp.run_in_twin(true_cfg, load, 0.20, 3.0, 1, seed), vr, cpd)          # 60 % of stall torque: above the 40 % cap
    assert not e.found and math.isnan(e.breakaway_share)
    assert fp.advice(float("nan"))["knocker_ok"] is False and fp.advice(0.15)["knocker_ok"] and not fp.advice(0.5)["knocker_ok"]


def test_csv_round_trip(tmp_path):
    seed, fam, true_cfg, est_cfg, load = case()
    vr, cpr = true_cfg["supply"]["V_rated"], true_cfg["encoder"]["output_cpr"]
    path = tmp_path / "log.csv"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["run_id", "t_s", "v_applied_V", "theta_counts"])
        for d in (1, -1):
            t, V, th = fp.run_in_twin(true_cfg, load, 0.10, 1.5, d, seed)
            for a, b, c in zip(t, V, th):
                w.writerow([f"run{d}", f"{a:.4f}", f"{b:.5f}", int(round(c * cpr / 360.0))])
    r = fp.analyze_csv(path, vr, cpr)
    assert r["n_found"] == 2 and r["breakaway_share"] == pytest.approx(0.15, rel=0.1) and "declare at most" in r["note"]


def test_noisy_coarse_encoder_does_not_trigger_a_false_breakaway():
    seed, fam, true_cfg, est_cfg, load = next(c for c in benchmark.universal_cases(13028, 1, families=("ratio1",)))   # 640 counts per revolution
    vr, cpd = true_cfg["supply"]["V_rated"], 360.0 / true_cfg["encoder"]["output_cpr"]
    e = fp.analyze(*fp.run_in_twin(true_cfg, load, 0.20, 3.0, 1, seed, noise_counts=3.0), vr, cpd)    # breakaway 60 % of stall torque: above the cap
    assert not e.found
    p = fp.FrictionProbe(0.001, 12.0, 0.04)
    rng = np.random.default_rng(0)
    [p(math.radians(float(rng.normal(0.0, 1.0)))) for _ in range(250)]                               # a rest with 1 deg of noise
    assert p.onset > math.radians(6 * 1.0 / math.sqrt(fp.AVG_SAMPLES) * 0.8)


def test_bad_logs_are_errors_not_a_silent_not_found():
    t = np.arange(2000) * 1e-3
    ok_v = np.linspace(0.0, 6.0, 2000)
    for args, msg in (((t[:1], ok_v[:1], np.zeros(1)), "at least 2"), ((t[:10], ok_v[:10], np.zeros(10)), "too short"),
                      ((t, ok_v, np.full(2000, np.nan)), "NaN"), ((np.zeros(2000), ok_v, np.zeros(2000)), "increase"),
                      ((t, np.linspace(0.0, 1.0, 2000), np.zeros(2000)), "cut short")):
        with pytest.raises(ValueError, match=msg):
            fp.analyze(*args, 12.0, 0.04)
    assert not fp.analyze(t, ok_v, np.zeros(2000), 12.0, 0.04).found        # a genuine no-motion log reaching the cap is still "not found"


def test_cli_reports_a_bad_log_without_a_traceback(tmp_path, capsys):
    path = tmp_path / "bad.csv"
    path.write_text("t_s,v_applied_V,theta_counts\n0,0,0\n0.001,0,0\n", encoding="utf-8")
    assert fp.main(["analyze", str(path), "--v-rated", "12", "--counts-per-rev", "9360"]) == 2
    assert "error:" in capsys.readouterr().err
