import pytest

from simulation.seeds_vs_constant import seed_differences


def rows(ret, margin=2.0):
    return {s: {"ret": str(ret + s), "margin": str(margin)} for s in range(10)}


def test_seed_minus_constant_and_pairing_guard():
    seeds = {"best_constant": rows(-5.0), "ppo_s0": rows(-4.0), "ppo": rows(-4.0)}
    refs = {"best_constant": rows(-5.0), "best_constant_ext": rows(-4.5)}
    res = seed_differences(seeds, refs, "best_constant_ext")
    assert [c["seed"] for c in res] == ["ppo_s0"]
    assert res[0]["n"] == 10 and res[0]["median"] == pytest.approx(0.5)
    refs["best_constant"] = rows(-6.0)
    with pytest.raises(ValueError):
        seed_differences(seeds, refs, "best_constant_ext")
