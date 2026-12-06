import yaml

import pytest

from simulation import paired_policies
from simulation.compare_controllers import ROOT


def test_v6_differs_from_v5_only_in_the_training_reward():
    v5, v6 = (yaml.safe_load((ROOT / "rl" / f"ppo_{v}.yaml").read_text(encoding="utf-8")) for v in ("v5", "v6"))
    assert v6["common"]["env"]["rl_env_overrides"].pop("reward") == {"w_band": 0.0}
    assert v5["common"]["env"]["rl_env_overrides"].pop("reward") == {"w_band": 1.0}
    assert v5 == v6
    base = yaml.safe_load((ROOT / "config" / "motor_parameters.yaml").read_text(encoding="utf-8"))["rl_env"]["reward"]
    assert base["w_band"] == 0.0                                         # 0 is the scored reward


def test_paired_differences_refuse_unpaired_runs():
    row = dict(margin="2", mass="1", length="0.1", target="90", ret="-5")
    a = {("static", s): dict(row, ret=str(-5 + s)) for s in range(6)}
    b = {("static", s): dict(row) for s in range(6)}
    assert paired_policies.differences(a, b)[0]["median"] == pytest.approx(2.5)
    b[("static", 0)] = dict(row, mass="1.5")
    with pytest.raises(ValueError):
        paired_policies.differences(a, b)
