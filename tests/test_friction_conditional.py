from tuning import friction_conditional as fc


def test_conditional_equals_one_of_the_two_other_laws_and_rows_are_complete():
    rows = fc.evaluate(1000, 1, cases=((0.02, 0.01), (0.20, 0.40), (0.0, 0.02)))
    assert {r["method"] for r in rows} == set(fc.METHODS) and len(rows) == 3 * 3 * len(fc.METHODS)
    by = {(r["family"], r["level"], r["method"]): r for r in rows}
    for (family, level, method), r in by.items():
        if method == "conditional":
            other = by[(family, level, "always" if r["integral"] else "none")]
            assert r["sse"] == other["sse"]
    assert all(r["integral"] for r in rows if r["method"] == "always")
    assert not any(r["integral"] for r in rows if r["method"] == "none")
    assert [q["label"] for q in fc.primary(rows)] == ["friction present", "friction declared but absent"]
    assert "Pre-set rule" in fc.render(rows, dict(motors=1, first_seed=1000))
