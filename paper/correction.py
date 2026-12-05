"""Numbers and tables for the scoring correction and experiments v5 and v6 (PRE-VALIDATION, simulation only).

Reads only committed per-episode files and writes ``generated/numbers_corr.tex``, ``numbers_corr.json``, ``tab_correction.tex`` and
``tab_v5.tex``. The "as first computed" columns come from the original result folders (legacy scoring); the re-evaluation reads
``results/v2_rescore_*`` and ``results/v2_sensitivity_v3``; v5 reads ``results/v5_compare_*`` and ``results/v5_sensitivity``; v6 reads
``results/v6_compare_*``, ``results/v6_sensitivity`` and ``results/v6_ref_v5`` (the frozen v5 policy on the v6 test seeds).

    python paper/correction.py            # or: make -C paper all
"""

from __future__ import annotations

import csv
import json
import math

import yaml
from analysis import GEN, REGIMES, RESULTS, ROOT, SETS, Comparison

from simulation.compare_controllers import holm
from simulation.holm_secondary import PAIRS, comparisons
from simulation.paired_policies import differences, load
from simulation.seeds_vs_constant import by_controller, seed_differences

SETS.update({
    "r_v3": dict(dir="v2_rescore_v3", seeds="100000-100199", status="re-evaluation, pre-specified", algo="ppo"),
    "r_v4_ppo": dict(dir="v2_rescore_v4_ppo", seeds="100000-100199", status="re-evaluation, secondary", algo="ppo"),
    "r_v4_sac": dict(dir="v2_rescore_v4_sac", seeds="100000-100199", status="re-evaluation, secondary", algo="sac"),
    "r_v4_td3": dict(dir="v2_rescore_v4_td3", seeds="100000-100199", status="re-evaluation, secondary", algo="td3"),
    "v5_static": dict(dir="v5_compare_static", seeds="110000-110199", status="v5, pre-specified", algo="ppo"),
    "v5_changes": dict(dir="v5_compare_changes", seeds="110000-110199", status="v5, secondary", algo="ppo"),
    "v5_ood": dict(dir="v5_compare_ood", seeds="110000-110199", status="v5, secondary", algo="ppo"),
    "v6_static": dict(dir="v6_compare_static", seeds="130000-130199", status="v6, pre-specified", algo="ppo"),
    "v6_changes": dict(dir="v6_compare_changes", seeds="130000-130199", status="v6, secondary", algo="ppo"),
    "v6_ood": dict(dir="v6_compare_ood", seeds="130000-130199", status="v6, secondary", algo="ppo"),
})
REG = {"static": "Static", "changes": "Changes", "ood": "Ood"}
SEEDWORD = ["A", "B", "C", "D", "E"]
RESCORE = {"r_v3": "CorrVThree", "r_v4_ppo": "CorrVFourPpo", "r_v4_sac": "CorrVFourSac", "r_v4_td3": "CorrVFourTd"}
ORIGINAL = {"r_v3": "v3_conf", "r_v4_ppo": "v4_ppo", "r_v4_sac": "v4_sac", "r_v4_td3": "v4_td3"}
PAIRNAME = {("ppo", "best_constant_ext"): "PpoExt", ("ppo", "scenario_fit"): "PpoRule", ("ppo", "best_constant"): "PpoConst",
            ("best_constant_ext", "best_constant"): "ExtConst", ("scenario_fit", "best_constant"): "RuleConst"}

macros: dict = {}


def sgn(x: float, nd: int = 2) -> str:
    return f"{x:+.{nd}f}".replace("-", r"\ensuremath{-}")


def p_tex(p: float) -> str:
    if p != p:
        return "--"
    if p >= 1e-3:
        return f"{p:.2g}"
    e = math.floor(math.log10(p))
    return rf"\ensuremath{{{p / 10 ** e:.1f}\times 10^{{{e}}}}}"


def add(name: str, value, source: str, tex: str) -> None:
    assert name.isalpha(), f"LaTeX macro names must be letters only: {name}"
    assert name not in macros, name
    macros[name] = dict(value=value, tex=tex, source=source)


def triple(name: str, med: float, lo: float, hi: float, source: str, nd: int = 2) -> None:
    for suffix, v in (("Med", med), ("Lo", lo), ("Hi", hi)):
        add(name + suffix, float(v), source, sgn(v, nd))


def ci_cell(s: dict) -> str:
    return f"{sgn(s['med'])} [{sgn(s['lo'])}, {sgn(s['hi'])}]"


def rescore_macros() -> None:
    for key, pre in RESCORE.items():
        c = Comparison(key)
        src = f"results/{SETS[key]['dir']}/per_episode.csv"
        for reg, R in REG.items():
            s = c.summary(reg, "ppo")
            triple(pre + R, s["med"], s["lo"], s["hi"], src)
            add(pre + R + "Mean", s["mean"], src, sgn(s["mean"]))
            add(pre + R + "Mlo", s["mlo"], src, sgn(s["mlo"]))
            add(pre + R + "Mhi", s["mhi"], src, sgn(s["mhi"]))
            add(pre + R + "N", s["n"], src, str(s["n"]))
            add(pre + R + "P", s["p"], src, p_tex(s["p"]))
            for i, n in enumerate(c.learned(reg)):
                v = c.summary(reg, n)["med"]
                add(f"{pre}{R}Seed{SEEDWORD[i]}Med", v, src, sgn(v))


def sensitivity_macros(folder: str, pre: str) -> None:
    path = RESULTS / folder / "per_episode.csv"
    src = f"results/{folder}/per_episode.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    primary = ("static", "ppo", "best_constant_ext") if pre in ("VFive", "VSix") else None
    fam = comparisons(rows, PAIRS)                                          # the Holm family of secondary_holm.md
    rest = [c for c in fam if (c["regime"], c["A"], c["B"]) != primary]
    adj = {(c["regime"], c["A"], c["B"]): p for c, p in zip(rest, holm([c["p"] for c in rest]))}
    for c in comparisons(rows, list(PAIRNAME)):
        name = pre + REG[c["regime"]] + PAIRNAME[(c["A"], c["B"])]
        triple(name, c["median"], c["lo"], c["hi"], src, 3)
        add(name + "P", c["p"], src, p_tex(c["p"]))
        key = (c["regime"], c["A"], c["B"])
        if key in adj:
            add(name + "Holm", adj[key], src, p_tex(adj[key]))
        if PAIRNAME[(c["A"], c["B"])] == "PpoExt":
            add(pre + REG[c["regime"]] + "N", c["n"], src, str(c["n"]))
    consts = json.loads((RESULTS / folder / "constants.json").read_text(encoding="utf-8"))
    for reg, R in REG.items():
        for tag, key in (("Ext", "best_constant_ext"), ("Orig", "best_constant")):
            for i, g in ((0, "Kp"), (1, "Ki"), (2, "Kd")):
                v = consts[reg][key][i]
                add(f"{pre}{R}{tag}{g}", v, f"results/{folder}/constants.json", f"{v:.2f}")


def experiment_macros(tag: str, pre: str) -> None:
    for reg, R in REG.items():
        c = Comparison(f"{tag}_{reg}")
        src = f"results/{tag}_compare_{reg}/per_episode.csv"
        f = c.feasible(reg)
        ref = c.arr(reg, "best_constant")[f].mean()
        orc = c.arr(reg, "random_search")[f].mean() - ref
        add(f"{pre}{R}OrcPct", 100 * orc / abs(ref), src, f"{100 * orc / abs(ref):.0f}")
        for i, n in enumerate(c.learned(reg)):
            v = c.summary(reg, n)["med"]
            add(f"{pre}{R}Seed{SEEDWORD[i]}Med", v, src, sgn(v))


def v6_extra_macros() -> None:
    """Primary-comparison means, every v6 seed against the extended constant (post hoc) and v6 minus v5 on the same seeds."""
    sens = RESULTS / "v6_sensitivity" / "per_episode.csv"
    rows = list(csv.DictReader(open(sens, encoding="utf-8")))
    for reg, R in REG.items():
        feas = [int(r["seed"]) for r in rows if r["regime"] == reg and r["controller"] == "ppo" and float(r["margin"]) >= 1.0]
        ret = {n: {int(r["seed"]): float(r["ret"]) for r in rows if r["regime"] == reg and r["controller"] == n} for n in ("ppo", "best_constant_ext", "scenario_fit")}
        for other, tag in (("best_constant_ext", "PpoExt"), ("scenario_fit", "PpoRule")):
            v = sum(ret["ppo"][k] - ret[other][k] for k in feas) / len(feas)
            add(f"VSix{R}{tag}Mean", v, "results/v6_sensitivity/per_episode.csv", sgn(v, 3))
        src = f"results/v6_compare_{reg}/per_episode.csv; results/v6_sensitivity/per_episode.csv"
        res = seed_differences(by_controller(RESULTS / f"v6_compare_{reg}" / "per_episode.csv", reg), by_controller(sens, reg), "best_constant_ext")
        for i, c in enumerate(res):
            name = f"VSix{R}Seed{SEEDWORD[i]}Ext"
            triple(name, c["median"], c["lo"], c["hi"], src, 3)
            add(name + "Mean", c["mean"], src, sgn(c["mean"], 3))
    src = "results/v6_sensitivity/per_episode.csv; results/v6_ref_v5/per_episode.csv"
    res = differences(load(RESULTS / "v6_sensitivity"), load(RESULTS / "v6_ref_v5"))
    for c, h in zip(res, holm([c["p"] for c in res])):
        name = "VSix" + REG[c["regime"]] + "MinusVFive"
        triple(name, c["median"], c["lo"], c["hi"], src, 3)
        add(name + "Mean", c["mean"], src, sgn(c["mean"], 3))
        add(name + "Holm", h, src, p_tex(h))


def artifact_macros() -> None:
    """The size of the S1 defect for the originally selected static constant: the legacy penalty for snapping its Ki to 0, w_gain_change * ln(Ki / 1e-9)."""
    old = json.loads((RESULTS / "controller_comparison_v3_fresh" / "selection.json").read_text(encoding="utf-8"))["static"]
    w = yaml.safe_load((ROOT / "config" / "motor_parameters.yaml").read_text(encoding="utf-8"))["rl_env"]["reward"]["w_gain_change"]
    ki = old["best_constant"][1]
    src = "results/controller_comparison_v3_fresh/selection.json; config/motor_parameters.yaml (rl_env.reward.w_gain_change)"
    add("CorrConstKi", ki, src, f"{ki:.4f}")
    shift = w * math.log(ki / 1e-9)
    add("CorrShift", shift, src, f"{shift:.3f}")


def correction_table() -> None:
    label = {"r_v3": "v3 PPO", "r_v4_ppo": "v4 PPO", "r_v4_sac": "v4 SAC", "r_v4_td3": "v4 TD3"}
    L = [r"\begin{table*}[t]", r"\centering", r"\small",
         r"\caption{Simulation. Validation-selected policy minus the best constant, paired median return difference with $95\,\%$ bootstrap interval, feasible scenarios: "
         r"as first computed (original scoring; seeds 60000+ for v3, 70000+ for v4) and re-evaluated with corrected scoring on seeds 100000--100199. Policies are unchanged. "
         r"The two columns differ in both scoring and seeds.}", r"\label{tab:correction}",
         r"\begin{tabular}{llll}", r"\toprule", r"Policy & Regime & As first computed (superseded) & Re-evaluated\\", r"\midrule"]
    for key, name in label.items():
        old, new = Comparison(ORIGINAL[key]), Comparison(key)
        for i, reg in enumerate(REGIMES):
            L.append(f"{name if i == 0 else ''} & {reg} & {ci_cell(old.summary(reg, 'ppo'))} & {ci_cell(new.summary(reg, 'ppo'))}\\\\")
        L.append(r"\midrule")
    L[-1] = r"\bottomrule"
    L += [r"\end{tabular}", r"\end{table*}"]
    (GEN / "tab_correction.tex").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


def sensitivity_table() -> None:
    names = [("PPO $-$ original-budget constant", "PpoConst"), ("PPO $-$ extended-search constant", "PpoExt"), ("PPO $-$ scenario rule", "PpoRule"),
             ("Extended $-$ original constant", "ExtConst"), ("Scenario rule $-$ original constant", "RuleConst")]
    L = [r"\begin{table*}[t]", r"\centering", r"\small",
         r"\caption{Simulation. Paired median return difference with $95\,\%$ bootstrap interval, feasible scenarios, against the stronger baselines: v3 PPO re-evaluated "
         r"with corrected scoring (seeds 100000+), v5 PPO on the wider plant randomisation (seeds 110000+) and v6 PPO, which differs from v5 only in training on the "
         r"scored return (seeds 130000+). Baselines are derived on validation seeds only; v5 and v6 share them.}",
         r"\label{tab:corrsens}", r"\begin{tabular}{llll}", r"\toprule", r"Comparison & static & changes & ood\\", r"\midrule"]
    for pre, head in (("CorrSens", "v3, re-evaluated"), ("VFive", "v5"), ("VSix", "v6")):
        L.append(rf"\multicolumn{{4}}{{l}}{{\emph{{{head}}}}}\\")
        for label, tag in names:
            cells = [f"{macros[pre + REG[r] + tag + 'Med']['tex']} [{macros[pre + REG[r] + tag + 'Lo']['tex']}, {macros[pre + REG[r] + tag + 'Hi']['tex']}]" for r in REGIMES]
            L.append(f"{label} & " + " & ".join(cells) + r"\\")
        L.append(r"\midrule")
    L[-1] = r"\bottomrule"
    L += [r"\end{tabular}", r"\end{table*}"]
    (GEN / "tab_v5.tex").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)
    macros.clear()
    rescore_macros()
    sensitivity_macros("v2_sensitivity_v3", "CorrSens")
    sensitivity_macros("v5_sensitivity", "VFive")
    sensitivity_macros("v6_sensitivity", "VSix")
    sensitivity_macros("v6_ref_v5", "VRef")
    experiment_macros("v5", "VFive")
    experiment_macros("v6", "VSix")
    v6_extra_macros()
    artifact_macros()
    correction_table()
    sensitivity_table()
    (GEN / "numbers_corr.tex").write_text("% generated by paper/correction.py - do not edit\n" + "\n".join(f"\\newcommand{{\\{k}}}{{{v['tex']}}}" for k, v in sorted(macros.items())) + "\n",
                                          encoding="utf-8", newline="\n")
    (GEN / "numbers_corr.json").write_text(json.dumps(macros, indent=1, sort_keys=True, default=float) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(macros)} macros and 2 tables")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
