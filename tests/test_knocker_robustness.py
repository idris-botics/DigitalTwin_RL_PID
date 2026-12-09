from tuning import knocker_robustness as kr, stress


def test_rows_cover_every_condition_and_the_noise_setting_is_restored():
    rows = kr.evaluate(1000, 1)
    assert {r["condition"] for r in rows} == {c[0] for c in kr.CONDITIONS} and {r["method"] for r in rows} == set(kr.METHODS)
    assert len(rows) == 3 * len(kr.CONDITIONS) * len(kr.LEVELS) * len(kr.METHODS)
    assert stress.NOISE_COUNTS == 1.0 and "breakaway 3.0" in kr.render(rows, dict(motors=1, first_seed=1000))
