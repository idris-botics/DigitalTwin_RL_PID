"""Open-loop breakaway probe: the static friction of a joint from a slow voltage ramp and the output encoder only (simulation only, PRE-VALIDATION).

With L = 0 the motor torque at standstill is proportional to the terminal voltage: stall torque x V / V_rated, whatever R, Kt and the gear ratio are. So the voltage at which a stuck
joint first moves is its BREAKAWAY torque as a share of the motor's stall torque. No current sensor and no datasheet value is used. Breakaway torque is at least the sliding friction
torque (here 1.0-3.0 times it), so the share is an upper bound for what to declare to ``auto_tune`` (B7: declare the upper estimate) and tells whether the knocker's pulse cap (40 % of
the voltage limit, B9) can break the joint away at all. Viscous friction and the gravity torque, if any, add to what is measured: use a horizontal free-inertia load.

Protocol (one run, one direction; repeat in both directions, several times): 0.2 s at 0 V; ramp the voltage up at 2 % of the voltage rating per second until the 20-sample mean of the angle has moved 0.1 deg (at least 3 encoder counts);
that voltage is the breakaway; then 0 V. (The threshold is also at least 6 standard errors of the 20-sample mean, with the noise measured during the 0.2 s rest.) Aborts at 40 % of the voltage rating without motion (breakaway above that is reported as not found). The joint moves by about the onset threshold plus what it coasts: the travel is reported. ``FrictionProbe``
is the state machine (in simulation it is the twin's ``feedforward`` with zero PID gains; also the firmware reference); ``analyze`` reads only a log (time, voltage, output angle), so the same
function is used on bench data.

    python -m tuning.friction_probe validate --first-seed 13000 --n 50 --jobs 6 --out results/friction_probe
    python -m tuning.friction_probe analyze bench_log.csv --v-rated 12 --counts-per-rev 9360
"""

from __future__ import annotations

import argparse
import copy
import csv
import dataclasses
import math
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Optional, Sequence

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

ONSET_DEG = 0.1                          # least onset threshold; the threshold used is max(this, ONSET_COUNTS encoder counts)
ONSET_COUNTS = 3.0
ONSET_SIGMAS = 6.0                       # the onset must also exceed this many standard errors of the 20-sample mean, with the noise measured during the rest at the start (B11b)
SLOPE_SHARE = 0.02                       # voltage ramp rate: 2 % of the voltage rating per second (a 12 V motor: 0.24 V/s)
CAP_SHARE = 0.40                         # the ramp stops at 40 % of the voltage rating (the knocker's pulse cap, B9)
AVG_SAMPLES = 20
QUIET_WINDOW_S = 0.1
QUIET_HOLD_S = 0.15
DWELL_S = 0.2


class FrictionProbe:
    """Voltage ramp state machine with the call signature of the twin's ``feedforward`` hook; ``direction`` is +1 or -1. Times are counted in calls of ``dt``."""

    def __init__(self, dt: float, v_rated: float, count_deg: float, direction: int = 1):
        if direction not in (1, -1) or dt <= 0 or v_rated <= 0 or count_deg <= 0:
            raise ValueError("invalid probe settings")
        self.dt, self.d, self.slope, self.v_cap = float(dt), int(direction), SLOPE_SHARE * float(v_rated), CAP_SHARE * float(v_rated)
        self.onset = math.radians(onset_deg(count_deg))
        self.reset()

    def reset(self) -> None:
        self.phase = "dwell"
        self.k = 0
        self.v = 0.0
        self._hist: List[float] = []
        self._theta0 = 0.0
        self.breakaway_V: Optional[float] = None

    def __call__(self, theta_meas: float, theta_ref: float = 0.0, omega_ref: float = 0.0, alpha_ref: float = 0.0) -> float:
        self.k += 1
        self._hist.append(theta_meas)
        if self.phase == "dwell":
            if self.k >= int(round(DWELL_S / self.dt)):
                self._theta0 = float(np.mean(self._hist))
                self.onset = max(self.onset, ONSET_SIGMAS * float(np.std(self._hist)) / math.sqrt(AVG_SAMPLES))
                self.phase = "up"
            return 0.0
        if self.phase == "up":
            self.v += self.slope * self.dt
            if abs(float(np.mean(self._hist[-AVG_SAMPLES:])) - self._theta0) > self.onset:
                self.breakaway_V = self.v
                self.phase = "done"
                return 0.0
            if self.v >= self.v_cap:
                self.phase = "done"
                return 0.0
            return self.d * self.v
        return 0.0


@dataclasses.dataclass
class Estimate:
    breakaway_share: float            # breakaway torque / stall torque; nan if the joint did not move
    travel_deg: float
    found: bool


def onset_deg(count_deg: float) -> float:
    """Angle the smoothed measurement must move to count as breakaway: ``ONSET_DEG`` or ``ONSET_COUNTS`` encoder counts, whichever is larger."""
    return max(ONSET_DEG, ONSET_COUNTS * float(count_deg))


def analyze(t: Sequence[float], V: Sequence[float], theta_deg: Sequence[float], v_rated: float, count_deg: float) -> Estimate:
    """One run, from the log alone. ``found`` is False if the joint never moved (breakaway above the probe's cap)."""
    t, V, th = np.asarray(t, float), np.abs(np.asarray(V, float)), np.asarray(theta_deg, float)
    if not (t.size == V.size == th.size) or t.size < 2:
        raise ValueError("the log needs the same number (at least 2) of time, voltage and angle samples")
    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(V)) and np.all(np.isfinite(th))):
        raise ValueError("the log contains NaN or infinite values: fix the logging, do not read this as 'not found'")
    dt = float(np.median(np.diff(t)))
    if not dt > 0.0:
        raise ValueError("the time stamps do not increase: the log needs the sample times")
    if t.size < int(round(DWELL_S / dt)) + AVG_SAMPLES:
        raise ValueError(f"the log is too short: it needs the {DWELL_S:g} s rest at 0 V and at least {AVG_SAMPLES} samples after it")
    n0 = max(1, int(round(DWELL_S / dt)))
    th0 = float(np.mean(th[:n0]))
    threshold = max(onset_deg(count_deg), ONSET_SIGMAS * float(np.std(th[:n0])) / math.sqrt(AVG_SAMPLES))
    smooth = np.convolve(th, np.ones(AVG_SAMPLES) / AVG_SAMPLES, mode="full")[:len(th)]
    moved = np.nonzero((np.abs(smooth - th0) > threshold) & (np.arange(len(th)) >= n0))[0]
    travel = float(np.max(np.abs(smooth - th0)))
    if moved.size == 0:
        if float(np.max(V)) < 0.9 * CAP_SHARE * v_rated:
            raise ValueError(f"no motion, but the voltage only reached {float(np.max(V)):.3g} V, below the probe's cap of {CAP_SHARE * v_rated:.3g} V: the log is cut short or the voltage was not applied; this is not 'not found'")
        return Estimate(float("nan"), travel, False)
    return Estimate(float(V[int(moved[0])] / v_rated), travel, True)


def combine(estimates: Sequence[Estimate]) -> dict:
    """Median breakaway share over the runs that moved (both directions); ``spread_share`` = largest deviation from the median; ``all_found`` False means some run never broke away."""
    ok = [e for e in estimates if e.found]
    travel = max((e.travel_deg for e in estimates), default=0.0)
    if not ok:
        return dict(n_runs=len(estimates), n_found=0, breakaway_share=float("nan"), spread_share=float("nan"), max_travel_deg=travel, all_found=False)
    b = float(np.median([e.breakaway_share for e in ok]))
    return dict(n_runs=len(estimates), n_found=len(ok), breakaway_share=b, spread_share=float(max(abs(e.breakaway_share - b) for e in ok)), max_travel_deg=travel, all_found=len(ok) == len(estimates))


KNOCKER_TESTED_SHARE = 0.30     # largest breakaway share at which B9 showed the knocker holding; 0.60 failed (pulse cap 40 % of the voltage limit)


def advice(breakaway_share: float) -> dict:
    """What a measured breakaway share means for the tuning tools. ``declare_coulomb_share`` is an UPPER bound for the sliding friction (sliding is at most the breakaway torque)."""
    if not math.isfinite(breakaway_share):
        return dict(declare_coulomb_share=None, knocker_ok=False,
                    note=f"the joint did not move below {CAP_SHARE * 100:.0f} % of the voltage rating: the static friction (or a jam, or a holding torque) exceeds what the probe and the knocker's pulse cap can deliver; find the cause before tuning")
    ok = breakaway_share <= KNOCKER_TESTED_SHARE
    return dict(declare_coulomb_share=float(breakaway_share), knocker_ok=bool(ok),
                note=(f"declare at most {breakaway_share * 100:.1f} % of the stall torque as Coulomb friction (an upper bound: sliding friction is lower than breakaway); " +
                      ("the knocker's pulse cap covers this breakaway torque" if ok else f"the breakaway torque is above {KNOCKER_TESTED_SHARE * 100:.0f} % of stall torque, where the knocker was not shown to work (B9): do not rely on it")))


def analyze_csv(path, v_rated: float, counts_per_rev: float) -> dict:
    """Bench log -> ``combine`` + ``advice``. Columns: ``t_s``, ``v_applied_V`` (or ``v_meas_V``), ``theta_counts`` (or ``theta_deg``); several runs may share the file, told apart by ``run_id``."""
    runs: Dict[str, Dict[str, list]] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            r = runs.setdefault(row.get("run_id", "run"), dict(t=[], V=[], th=[]))
            r["t"].append(float(row["t_s"]))
            r["V"].append(float(row.get("v_applied_V") or row["v_meas_V"]))
            r["th"].append(float(row["theta_deg"]) if row.get("theta_deg") not in (None, "") else float(row["theta_counts"]) * 360.0 / counts_per_rev)
    ests = [analyze(r["t"], r["V"], r["th"], v_rated, 360.0 / counts_per_rev) for r in runs.values()]
    out = combine(ests)
    out.update(advice(out["breakaway_share"]))
    return out


def run_in_twin(true_cfg: dict, load, level: float, breakaway: float, direction: int, seed: int, noise_counts: float = 1.0, backlash_deg: float = 1.0,
                duration_s: float = 24.0):
    """Simulate one probe run on the full twin with stick-slip friction (sliding = ``level`` x stall torque, breakaway = ``breakaway`` x sliding), no PID action. Returns (t, V, theta_deg)."""
    from models.factory import build_twin_from_config
    from models.joint import Joint, JointParams
    from tuning import stiction, stress

    cfg = copy.deepcopy(true_cfg)
    cfg["gearbox"]["backlash_deg"] = backlash_deg
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, arm_mass_kg=load.arm_mass_kg, gravity_on=False))
    dt = cfg["simulation"]["control_loop_dt_s"]
    count_deg = 360.0 / cfg["encoder"]["output_cpr"]
    probe = FrictionProbe(dt, cfg["supply"]["V_rated"], count_deg, direction)
    tw = build_twin_from_config(cfg, 0.0, 0.0, 0.0, joint=joint, feedforward=probe, delay_steps=stress.EXTRA_DELAY, noise_counts=noise_counts, seed=seed)
    if level > 0.0:
        sliding = tw.gearbox.reflect_load_torque_to_motor(level * stress.stall_torque_out(cfg))
        tw.motor = stiction.StictionMotor(tw.motor, sliding, breakaway * sliding)
    n = int(round(duration_s / dt))
    log = tw.run(0.0, n)
    return np.asarray(log["t"]), np.asarray(log["V_applied"]), np.degrees(np.asarray(log["theta_out_meas"]))


LEVELS = (0.02, 0.05, 0.10, 0.20)        # sliding friction, share of the true stall torque
RATIOS = (1.0, 1.5, 3.0)                 # breakaway / sliding
NOISE = (1.0, 3.0)                       # encoder noise, counts rms
RELEVANT = 0.05                          # the accuracy criteria apply where the true breakaway share is at least this and at most CAP_SHARE


def _case_rows(job) -> List[dict]:
    seed, fam, true_cfg, est_cfg, load = job
    vr, cpd = true_cfg["supply"]["V_rated"], 360.0 / true_cfg["encoder"]["output_cpr"]
    rows = []
    for noise in NOISE:
        for level in LEVELS:
            for ratio in RATIOS:
                ests = [analyze(*run_in_twin(true_cfg, load, level, ratio, d, seed, noise_counts=noise), vr, cpd) for d in (1, -1)]
                c = combine(ests)
                true_b = level * ratio
                rows.append(dict(seed=seed, family=fam, noise=noise, level=level, ratio=ratio, true_breakaway=true_b, est_breakaway=c["breakaway_share"],
                                 rel=(c["breakaway_share"] / true_b if c["n_found"] else float("nan")), n_found=c["n_found"], travel_deg=c["max_travel_deg"]))
    return rows


def evaluate(first_seed: int, n: int, jobs: int = 1) -> List[dict]:
    from tuning import benchmark, stiction

    work = [c for c in benchmark.universal_cases(first_seed, n, families=stiction.FREE) if c[3] is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    with ProcessPoolExecutor(jobs) as pool:
        return [r for rs in pool.map(_case_rows, work) for r in rs]


def criteria(rows: List[dict]) -> dict:
    """PRE-SPECIFIED (B11): on the cases whose true breakaway share lies in [RELEVANT, CAP_SHARE], (a) both directions found in at least 99 %, (b) median estimate / truth in [0.95, 1.15] and
    90th percentile at most 1.30, (c) 95th percentile of travel at most 10 deg and maximum at most 30 deg; (d) no estimate at all where the true share is above CAP_SHARE + 0.05."""
    rel = [r for r in rows if RELEVANT <= r["true_breakaway"] <= CAP_SHARE]
    above = [r for r in rows if r["true_breakaway"] > CAP_SHARE + 0.05]
    ratio = np.array([r["rel"] for r in rel if r["n_found"] == 2])
    out = dict(n=len(rel), found_both=float(np.mean([r["n_found"] == 2 for r in rel])), median=float(np.median(ratio)), p90=float(np.percentile(ratio, 90)),
               travel_p95=float(np.percentile([r["travel_deg"] for r in rel], 95)), travel_max=float(max(r["travel_deg"] for r in rel)),
               false_found_above_cap=int(sum(r["n_found"] > 0 for r in above)), n_above=len(above))
    out["passed"] = bool(out["found_both"] >= 0.99 and 0.95 <= out["median"] <= 1.15 and out["p90"] <= 1.30 and out["travel_p95"] <= 10.0 and out["travel_max"] <= 30.0 and out["false_found_above_cap"] == 0)
    return out


def render(rows: List[dict], meta: dict) -> str:
    c = criteria(rows)
    L = ["# Experiment B11b: breakaway probe (amended) (simulation only, pre-validation)", "",
         f"{meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 0/1/4; stick-slip friction, 1 deg of play, 2 samples of delay; encoder noise 1 and 3 counts; both directions.", "",
         "## Pre-specified criteria (true breakaway share between 5 % and 40 % of stall torque)", "",
         f"- cases: {c['n']}; both directions broke away: {c['found_both'] * 100:.1f} % (need >= 99)",
         f"- estimate / truth: median {c['median']:.3f} (need 0.95-1.15), 90th percentile {c['p90']:.3f} (need <= 1.30)",
         f"- joint travel: 95th percentile {c['travel_p95']:.1f} deg (need <= 10), maximum {c['travel_max']:.1f} deg (need <= 30)",
         f"- estimates returned where the true breakaway is above {CAP_SHARE * 100 + 5:.0f} %: {c['false_found_above_cap']} of {c['n_above']} (need 0)",
         f"- **all met: {c['passed']}**", "", "## Per condition (descriptive)", "",
         "| noise (counts) | sliding friction | breakaway / sliding | true breakaway | cases | found in both directions | estimate / truth median [p10, p90] | max travel deg |", "|---|---|---|---|---|---|---|---|"]
    for noise in NOISE:
        for level in LEVELS:
            for ratio in RATIOS:
                rs = [r for r in rows if r["noise"] == noise and r["level"] == level and r["ratio"] == ratio]
                ok = [r["rel"] for r in rs if r["n_found"] == 2]
                q = f"{np.median(ok):.2f} [{np.percentile(ok, 10):.2f}, {np.percentile(ok, 90):.2f}]" if ok else "none found"
                L.append(f"| {noise:g} | {level:g} | {ratio:g} | {level * ratio:g} | {len(rs)} | {np.mean([r['n_found'] == 2 for r in rs]) * 100:.0f} % | {q} | {max(r['travel_deg'] for r in rs):.1f} |")
    L += ["", "Not covered: viscous or velocity-dependent friction, gravity loads, a real driver (dead band, PWM resolution), supply sag, temperature, real encoders (index glitches), real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="breakaway probe: simulated validation, or analysis of a bench log")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("--first-seed", type=int, required=True)
    v.add_argument("--n", type=int, default=50)
    v.add_argument("--jobs", type=int, default=1)
    v.add_argument("--out", required=True)
    b = sub.add_parser("analyze")
    b.add_argument("csv")
    b.add_argument("--v-rated", type=float, required=True, help="voltage rating of the motor/supply that defines stall torque [V]")
    b.add_argument("--counts-per-rev", type=float, required=True, help="output-shaft encoder counts per revolution")
    a = ap.parse_args(argv)
    if a.cmd == "analyze":
        try:
            r = analyze_csv(a.csv, a.v_rated, a.counts_per_rev)
        except (ValueError, KeyError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"runs {r['n_runs']}, broke away {r['n_found']}, breakaway share {r['breakaway_share']:.4g} (spread {r['spread_share']:.3g}), max travel {r['max_travel_deg']:.2f} deg")
        print(r["note"])
        return 0
    if a.first_seed < 14000:
        print("note: seeds below 14000 are training/development or used motors; the pre-specified held-out set for the amended probe is 14000-14049", file=sys.stderr)
    rows = evaluate(a.first_seed, a.n, jobs=a.jobs)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    md = render(rows, dict(motors=a.n, first_seed=a.first_seed))
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
