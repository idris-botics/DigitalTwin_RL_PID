import csv

from simulation import holm_secondary


def test_holm_family_excludes_primary_and_infeasible(tmp_path):
    ret = dict(best_constant=-5.0, best_constant_ext=-4.5, scenario_fit=-4.0, ppo=-3.0)
    rows = [dict(regime="static", controller=n, seed=s, margin=0.5 if s == 0 else 2.0, ret=v + 0.01 * s * (n == "ppo")) for s in range(12) for n, v in ret.items()]
    with open(tmp_path / "per_episode.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    res = holm_secondary.comparisons(rows)
    assert len(res) == len(holm_secondary.PAIRS) and all(c["n"] == 11 for c in res)
    assert holm_secondary.main([str(tmp_path), "--primary", "static:ppo:best_constant_ext"]) == 0
    text = (tmp_path / "secondary_holm.md").read_text(encoding="utf-8")
    assert "Holm over the 3 comparisons" in text and text.count("| primary |") == 1
