from tuning import knocker_gravity as kg


def test_rows_decision_and_render_on_one_training_motor():
    rows = kg.evaluate(1000, 1, levels=(0.10, 0.0))
    assert {r["method"] for r in rows} == set(kg.METHODS) and len(rows) == len(kg.MARGINS) * 2 * len(kg.METHODS)
    assert all(r["Ki"] > 0 for r in rows)                      # the law's gains carry integral action on a gravity load
    assert [q["label"] for q in kg.primary(rows)] == ["friction present", "no friction"]
    assert "Pre-set rule" in kg.render(rows, dict(motors=1, first_seed=1000))
