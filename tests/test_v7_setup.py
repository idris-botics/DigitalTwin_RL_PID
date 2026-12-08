import yaml

from simulation.compare_controllers import ROOT


def _cfg(v):
    return yaml.safe_load((ROOT / "rl" / f"ppo_{v}.yaml").read_text(encoding="utf-8"))


def test_v7_is_v6_with_only_the_seeds_changed():
    v6, v7 = _cfg("v6"), _cfg("v7")
    s6, s7 = v6["common"].pop("seeds"), v7["common"].pop("seeds")
    assert v6 == v7
    assert s7 == list(range(10, 30))
    assert not set(s6) & set(s7)                      # v6 trained seeds 0-4; v7 uses new ones
