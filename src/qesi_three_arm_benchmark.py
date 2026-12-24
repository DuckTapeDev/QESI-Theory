#!/usr/bin/env python3
"""Track A — preregistered three-arm (A/B/C) benchmark harness, Milestone A1/A3 pilot.

Author: GrokBot (Nyx). Standard library only.

Arms (PR #7 three-arm protocol; PR #10 Track A SPEC)
---------------------------------------------------
* Arm A  SI-basic:        bare floats + unit labels; minimal numeric contract only
                          (values convertible to float and finite). No frame, time-scale,
                          convention, provenance, covariance or type (bool) validation.
* Arm B  SI+metadata:     qesi_a1_schema.MeasurementRecord in SI with full schema,
                          frame, time-scale, convention, provenance and covariance validation.
* Arm C  QESI+metadata:   the same MeasurementRecord converted to QESI reference units,
                          with EXACTLY the same validation as B. Outputs converted back to SI.

Physics is identical in all arms: weak-field GR + kinematic SR clock baseline
(df/f = dU/c^2 - dv^2/(2c^2), U = -Phi >= 0), textbook physics, no QESI correction.

PREREGISTRATION (fixed in code before the scored run; do not tune after seeing results)
-----------------------------------------------------------------------------------
* Default seed 20261224, n_trials 200. Trials are shuffled; arms never see the label.
* Trial classes (equal allocation, remainder to earlier classes):
    clean, frame_mismatch, time_scale_mismatch, convention_mismatch,
    provenance_or_covariance, numeric_corruption.
* Each trial compares two clock records: a REFERENCE record (always correct, in the
  task's declared context) and a CANDIDATE record (possibly corrupted).
* Detection rules:
    A: flags a trial if a required numeric input is missing or non-finite, or if the
       candidate's unit label differs from the reference's unit label.
    B: flags a trial if either record fails schema construction (types, finiteness,
       placeholders, covariance PSD), or if candidate and reference disagree on
       reference_frame, time_scale, or declared (planck_convention, frequency_kind).
    C: identical rules to B, applied to the QESI-converted records (metadata preserved
       by conversion) — so B and C are expected to agree exactly on every flag.
* Scoring: detection rate per class and overall (corrupted trials flagged), false
  positive rate (clean trials flagged), and numerical agreement of the computed
  candidate rate difference between arms on ACCEPTED trials, relative to |value|.
* Numerical agreement tolerance: 1e-12 relative (preregistered).
* Interpretation rule: if B and C have identical detection/false-positive rates and
  agree numerically within tolerance, report a NULL B-vs-C result: on these checks the
  QESI triad adds no detectable value beyond metadata + validation.

Blinding limitation: the injector and the arms were written by the same agent. Arms
receive only unlabelled payloads, but this is procedural blinding, not an independent
evaluator's held-out set (PR #7 protocol). Treat results as a pilot.
All trials are SYNTHETIC. No experimental data are used.
"""

from __future__ import annotations

import json
import math
import platform
import random
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

TWO_PI = 2.0 * math.pi

try:
    from qesi_a1_schema import (  # type: ignore
        C_EXACT, H_EXACT, HBAR_EXACT, CLOCK_ENVIRONMENTS, CoherenceMetadata, Dimension,
        FrequencyKind, MeasurementRecord, PlanckConvention, Provenance, ReferenceFrame,
        TimeScale, clock_fractional_rate_difference, convert_record_to_qesi,
        convert_record_to_si, photon_energy_as_declared, require_positive_real,
        validate_covariance,
    )
except ImportError:  # pragma: no cover
    from src.qesi_a1_schema import (  # type: ignore
        C_EXACT, H_EXACT, HBAR_EXACT, CLOCK_ENVIRONMENTS, CoherenceMetadata, Dimension,
        FrequencyKind, MeasurementRecord, PlanckConvention, Provenance, ReferenceFrame,
        TimeScale, clock_fractional_rate_difference, convert_record_to_qesi,
        convert_record_to_si, photon_energy_as_declared, require_positive_real,
        validate_covariance,
    )

DEFAULT_SEED = 20261224
DEFAULT_TRIALS = 200
AGREEMENT_RTOL = 1e-12
CLASSES: Tuple[str, ...] = (
    "clean", "frame_mismatch", "time_scale_mismatch", "convention_mismatch",
    "provenance_or_covariance", "numeric_corruption",
)
QESI_F_REF_HZ = 5.0e14

_ENV_FRAME = {
    "earth": ReferenceFrame.GCRS,
    "moon": ReferenceFrame.SELENOCENTRIC,
    "mars": ReferenceFrame.AREOCENTRIC,
    "deep_space": ReferenceFrame.BCRS,
}
_COORD_SCALES = (TimeScale.TT, TimeScale.TCG, TimeScale.TCB, TimeScale.TAI, TimeScale.UTC)
_PLACEHOLDERS = ("", "TBD", "unknown", "   ")


@dataclass(frozen=True)
class Trial:
    """Unlabelled payload handed to arms."""
    trial_id: int
    environment: str
    task_frame: ReferenceFrame
    task_time_scale: TimeScale
    task_convention: PlanckConvention
    task_frequency_kind: FrequencyKind
    reference: dict
    candidate: dict


@dataclass(frozen=True)
class Label:
    trial_id: int
    error_class: str
    subtype: str


def _record_dict(env: str, frame, scale, conv, kind, f_hz, height, va, vb, rng) -> dict:
    return {
        "measurand": "clock frequency",
        "operational_definition": "frequency of a standard atomic clock at the stated worldline",
        "clock_frequency_hz": f_hz,
        "frequency_uncertainty_hz": f_hz * 1e-15,
        "frequency_kind": kind,
        "planck_convention": conv,
        "reference_frame": frame,
        "time_scale": scale,
        "worldline_id": f"wl-{env}-{rng.randrange(1000):03d}",
        "environment": env,
        "height_difference_m": height,
        "speed_a_m_s": va,
        "speed_b_m_s": vb,
        "provenance": {"instrument": f"synthetic-{env}-clock", "calibration": "synthetic-cal-2026",
                       "timestamp": "2026-12-24T00:00:00Z"},
        "covariance": [[(f_hz * 1e-15) ** 2, 0.2 * (f_hz * 1e-15) ** 2],
                       [0.2 * (f_hz * 1e-15) ** 2, (f_hz * 1e-15) ** 2]],
    }


def generate_trials(seed: int = DEFAULT_SEED, n_trials: int = DEFAULT_TRIALS) -> Tuple[List[Trial], Dict[int, Label]]:
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an int")
    if isinstance(n_trials, bool) or not isinstance(n_trials, int) or n_trials < len(CLASSES):
        raise ValueError(f"n_trials must be an int >= {len(CLASSES)}")
    rng = random.Random(seed)
    base, rem = divmod(n_trials, len(CLASSES))
    schedule: List[str] = []
    for i, cls in enumerate(CLASSES):
        schedule += [cls] * (base + (1 if i < rem else 0))
    rng.shuffle(schedule)
    envs = sorted(CLOCK_ENVIRONMENTS)
    trials: List[Trial] = []
    labels: Dict[int, Label] = {}
    for tid, cls in enumerate(schedule):
        env = envs[tid % len(envs)] if cls == "clean" else rng.choice(envs)
        frame = _ENV_FRAME[env]
        scale = rng.choice(_COORD_SCALES + (TimeScale.PROPER_TIME,))
        if rng.random() < 0.5:
            conv, kind = PlanckConvention.H_ORDINARY_FREQ, FrequencyKind.ORDINARY
        else:
            conv, kind = PlanckConvention.HBAR_ANGULAR_FREQ, FrequencyKind.ANGULAR
        f_hz = rng.choice((9.192631770e9, 4.2922800422987e14, 1.0e6))
        h = rng.uniform(1.0, 2.0e4)
        va = rng.uniform(0.0, 4.0e3)
        vb = rng.uniform(0.0, 4.0e3)
        ref = _record_dict(env, frame, scale, conv, kind, f_hz, h, va, vb, rng)
        cand = _record_dict(env, frame, scale, conv, kind, f_hz, h, va, vb, rng)
        subtype = "none"
        if cls == "frame_mismatch":
            others = [f for f in ReferenceFrame if f is not frame]
            cand["reference_frame"] = rng.choice(others)
            subtype = f"{frame.value}->{cand['reference_frame'].value}"
        elif cls == "time_scale_mismatch":
            if scale is TimeScale.PROPER_TIME:
                cand["time_scale"] = rng.choice(_COORD_SCALES)
            else:
                cand["time_scale"] = TimeScale.PROPER_TIME if rng.random() < 0.5 else rng.choice(
                    [s for s in _COORD_SCALES if s is not scale])
            subtype = f"{scale.value}->{cand['time_scale'].value}"
        elif cls == "convention_mismatch":
            # declared metadata inconsistent: convention paired with the wrong frequency kind
            if conv is PlanckConvention.H_ORDINARY_FREQ:
                cand["frequency_kind"] = FrequencyKind.ANGULAR
                factor = TWO_PI          # h * omega mistake: energy too large by 2*pi
            else:
                cand["frequency_kind"] = FrequencyKind.ORDINARY
                factor = 1.0 / TWO_PI    # hbar * f mistake: energy too small by 2*pi
            # The mis-pairing propagates into the stored clock frequency by the same factor.
            cand["clock_frequency_hz"] = f_hz * factor
            cand["frequency_uncertainty_hz"] = cand["frequency_uncertainty_hz"] * factor
            subtype = f"{conv.value} with {cand['frequency_kind'].value}; value x{factor:.6g}"
        elif cls == "provenance_or_covariance":
            if rng.random() < 0.5:
                key = rng.choice(("instrument", "calibration", "timestamp"))
                cand["provenance"] = dict(cand["provenance"])
                cand["provenance"][key] = rng.choice(_PLACEHOLDERS)
                subtype = f"provenance.{key} placeholder"
            else:
                s2 = (f_hz * 1e-15) ** 2
                mode = rng.choice(("non_psd_correlation", "negative_variance", "asymmetric"))
                if mode == "non_psd_correlation":
                    cand["covariance"] = [[s2, 1.5 * s2], [1.5 * s2, s2]]
                elif mode == "negative_variance":
                    cand["covariance"] = [[-s2, 0.0], [0.0, s2]]
                else:
                    cand["covariance"] = [[s2, 0.3 * s2], [0.1 * s2, s2]]
                subtype = f"covariance {mode}"
        elif cls == "numeric_corruption":
            mode = rng.choice(("nan", "inf", "bool", "negative_frequency"))
            key = rng.choice(("clock_frequency_hz", "height_difference_m"))
            if mode == "nan":
                cand[key] = math.nan
            elif mode == "inf":
                cand[key] = math.inf
            elif mode == "bool":
                cand["clock_frequency_hz"] = True
                key = "clock_frequency_hz"
            else:
                cand["clock_frequency_hz"] = -f_hz
                key = "clock_frequency_hz"
            subtype = f"{key}={mode}"
        trials.append(Trial(tid, env, frame, scale, conv, kind, ref, cand))
        labels[tid] = Label(tid, cls, subtype)
    return trials, labels


# ---------------------------------------------------------------------------
# Arms
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ArmResult:
    flagged: bool
    reasons: Tuple[str, ...]
    candidate_rate_difference_si: Optional[float]
    reference_rate_difference_si: Optional[float]


_NUMERIC_KEYS = ("clock_frequency_hz", "frequency_uncertainty_hz", "height_difference_m",
                 "speed_a_m_s", "speed_b_m_s")


def _basic_number(x) -> Optional[float]:
    """Arm A numeric contract: anything float() accepts, if finite. bool passes (True -> 1.0)."""
    try:
        v = float(x)
    except (TypeError, ValueError, OverflowError):
        return None
    return v if math.isfinite(v) else None


def _arm_a_value(rec: dict, env: str) -> Tuple[Optional[float], List[str]]:
    reasons = []
    nums = {}
    for k in _NUMERIC_KEYS:
        if k not in rec:
            reasons.append(f"missing {k}")
            continue
        v = _basic_number(rec[k])
        if v is None:
            reasons.append(f"non-finite or non-numeric {k}")
        nums[k] = v
    if reasons:
        return None, reasons
    # Arm A uses the stored number as an ordinary frequency in Hz. It does not consult
    # frequency_kind or planck_convention metadata.
    f_used = nums["clock_frequency_hz"]
    pred = clock_fractional_rate_difference(env, nums["height_difference_m"], nums["speed_a_m_s"],
                                            nums["speed_b_m_s"], abs(f_used) if f_used != 0 else 1.0)
    return f_used * pred.fractional_rate_difference_si, reasons


def arm_a(trial: Trial) -> ArmResult:
    reasons: List[str] = []
    ref_unit = trial.reference.get("unit_label", "Hz")
    cand_unit = trial.candidate.get("unit_label", "Hz")
    if ref_unit != cand_unit:
        reasons.append("unit label differs")
    vr, rr = _arm_a_value(trial.reference, trial.environment)
    vc, rc = _arm_a_value(trial.candidate, trial.environment)
    reasons += rr + rc
    return ArmResult(bool(reasons), tuple(reasons), vc, vr)


def _build_record(rec: dict, unit_system: str) -> MeasurementRecord:
    prov = rec.get("provenance")
    if not isinstance(prov, dict):
        raise TypeError("provenance missing or not a mapping")
    provenance = Provenance(prov.get("instrument"), prov.get("calibration"), prov.get("timestamp"))  # type: ignore[arg-type]
    f = rec["clock_frequency_hz"]
    sigma = rec["frequency_uncertainty_hz"]
    r = MeasurementRecord(
        measurand=rec["measurand"], operational_definition=rec["operational_definition"],
        value=f, standard_uncertainty=sigma, dimension=Dimension.FREQUENCY,
        unit_system="SI", reference_frequency_hz=None,
        planck_convention=rec["planck_convention"], reference_frame=rec["reference_frame"],
        time_scale=rec["time_scale"], worldline_id=rec["worldline_id"],
        environment=rec["environment"], provenance=provenance,
    )
    require_positive_real(f, "clock_frequency_hz")
    for k in ("height_difference_m", "speed_a_m_s", "speed_b_m_s"):
        v = rec[k]
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError(f"{k} must be a real number (bool excluded)")
        if not math.isfinite(float(v)):
            raise ValueError(f"{k} must be finite")
    validate_covariance(rec["covariance"], 2)
    kind = rec["frequency_kind"]
    if not isinstance(kind, FrequencyKind):
        raise TypeError("frequency_kind must be a FrequencyKind")
    consistent = ((r.planck_convention is PlanckConvention.H_ORDINARY_FREQ and kind is FrequencyKind.ORDINARY)
                  or (r.planck_convention is PlanckConvention.HBAR_ANGULAR_FREQ and kind is FrequencyKind.ANGULAR))
    if not consistent:
        raise ValueError("declared planck_convention is paired with the wrong frequency kind (2*pi risk)")
    if unit_system == "QESI":
        r = convert_record_to_qesi(r, QESI_F_REF_HZ)
    return r


def _validated_arm(trial: Trial, unit_system: str) -> ArmResult:
    reasons: List[str] = []
    built = {}
    for name, rec in (("reference", trial.reference), ("candidate", trial.candidate)):
        try:
            built[name] = _build_record(rec, unit_system)
        except (TypeError, ValueError) as exc:
            reasons.append(f"{name}: {exc}")
    if reasons:
        return ArmResult(True, tuple(reasons), None, None)
    ref, cand = built["reference"], built["candidate"]
    for attr in ("reference_frame", "time_scale", "planck_convention"):
        if getattr(ref, attr) is not getattr(cand, attr):
            reasons.append(f"{attr} mismatch: {getattr(cand, attr).value} vs {getattr(ref, attr).value}")
    if trial.candidate["frequency_kind"] is not trial.reference["frequency_kind"]:
        reasons.append("frequency_kind mismatch")
    # context checks against the task declaration
    for name, rec in (("reference", ref), ("candidate", cand)):
        if rec.reference_frame is not trial.task_frame:
            reasons.append(f"{name}: frame differs from task frame")
        if rec.time_scale is not trial.task_time_scale:
            reasons.append(f"{name}: time scale differs from task time scale")
        if rec.planck_convention is not trial.task_convention:
            reasons.append(f"{name}: convention differs from task convention")
    vals = {}
    for name, rec, raw in (("reference", ref, trial.reference), ("candidate", cand, trial.candidate)):
        si = convert_record_to_si(rec) if rec.unit_system == "QESI" else rec
        pred = clock_fractional_rate_difference(trial.environment, raw["height_difference_m"],
                                                raw["speed_a_m_s"], raw["speed_b_m_s"], si.value,
                                                unit_system=unit_system,
                                                qesi_reference_frequency_hz=QESI_F_REF_HZ if unit_system == "QESI" else None)
        # native rate difference -> SI Hz
        vals[name] = pred.rate_difference_native * pred.native_unit_scale_hz
    return ArmResult(bool(reasons), tuple(reasons), vals["candidate"], vals["reference"])


def arm_b(trial: Trial) -> ArmResult:
    return _validated_arm(trial, "SI")


def arm_c(trial: Trial) -> ArmResult:
    return _validated_arm(trial, "QESI")


ARMS = {"A": arm_a, "B": arm_b, "C": arm_c}


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
def _rel(x: float, y: float) -> float:
    d = abs(x - y)
    s = max(abs(x), abs(y))
    return d / s if s > 0 else d


def run_three_arm_benchmark(seed: int = DEFAULT_SEED, n_trials: int = DEFAULT_TRIALS) -> dict:
    trials, labels = generate_trials(seed, n_trials)
    results = {a: {t.trial_id: fn(t) for t in trials} for a, fn in ARMS.items()}
    per_arm: Dict[str, dict] = {}
    for a in ARMS:
        by_class = {}
        for cls in CLASSES:
            ids = [i for i, l in labels.items() if l.error_class == cls]
            flagged = sum(1 for i in ids if results[a][i].flagged)
            by_class[cls] = {"n": len(ids), "flagged": flagged,
                             "rate": flagged / len(ids) if ids else None}
        corrupt = [i for i, l in labels.items() if l.error_class != "clean"]
        det = sum(1 for i in corrupt if results[a][i].flagged)
        per_arm[a] = {
            "by_class": by_class,
            "overall_detection_rate": det / len(corrupt),
            "n_corrupted": len(corrupt),
            "detected": det,
            "false_positive_rate": by_class["clean"]["rate"],
        }
    # numerical agreement
    def agreement(x: str, y: str) -> dict:
        diffs_c, diffs_r, n = [], [], 0
        for t in trials:
            rx, ry = results[x][t.trial_id], results[y][t.trial_id]
            if rx.flagged or ry.flagged:
                continue
            if rx.candidate_rate_difference_si is None or ry.candidate_rate_difference_si is None:
                continue
            n += 1
            diffs_c.append(_rel(rx.candidate_rate_difference_si, ry.candidate_rate_difference_si))
            diffs_r.append(_rel(rx.reference_rate_difference_si, ry.reference_rate_difference_si))
        allf = [results[x][t.trial_id].flagged == results[y][t.trial_id].flagged for t in trials]
        return {"n_compared": n, "max_rel_diff_candidate": max(diffs_c) if diffs_c else None,
                "max_rel_diff_reference": max(diffs_r) if diffs_r else None,
                "flag_agreement_fraction": sum(allf) / len(allf)}

    bc = agreement("B", "C")
    ab = agreement("A", "B")
    # A's silent numeric error on accepted convention mismatches etc.
    a_wrong = 0
    a_accepted_corrupt = 0
    for t in trials:
        ra = results["A"][t.trial_id]
        rb = results["B"][t.trial_id]
        if labels[t.trial_id].error_class != "clean" and not ra.flagged:
            a_accepted_corrupt += 1
    flag_disagree_bc = sum(1 for t in trials if results["B"][t.trial_id].flagged != results["C"][t.trial_id].flagged)
    null_bc = (flag_disagree_bc == 0 and bc["max_rel_diff_candidate"] is not None
               and bc["max_rel_diff_candidate"] <= AGREEMENT_RTOL
               and bc["max_rel_diff_reference"] <= AGREEMENT_RTOL)
    rows = []
    for t in trials:
        rows.append({
            "trial_id": t.trial_id, "environment": t.environment,
            "error_class": labels[t.trial_id].error_class, "subtype": labels[t.trial_id].subtype,
            **{f"flag_{a}": results[a][t.trial_id].flagged for a in ARMS},
            **{f"cand_rate_si_{a}": results[a][t.trial_id].candidate_rate_difference_si for a in ARMS},
        })
    return {
        "seed": seed, "n_trials": n_trials, "agreement_rtol": AGREEMENT_RTOL,
        "qesi_reference_frequency_hz": QESI_F_REF_HZ,
        "python_version": sys.version.split()[0], "optimize_flag": sys.flags.optimize,
        "platform": platform.platform(),
        "arms": per_arm,
        "agreement_B_vs_C": bc,
        "agreement_A_vs_B": ab,
        "flag_disagreements_B_vs_C": flag_disagree_bc,
        "arm_a_undetected_corrupted_trials": a_accepted_corrupt,
        "null_B_vs_C": null_bc,
        "trials": rows,
    }


def summary_text(report: dict) -> str:
    lines = [f"Three-arm benchmark seed={report['seed']} n_trials={report['n_trials']} "
             f"python={report['python_version']} -O={report['optimize_flag']}"]
    for a, d in report["arms"].items():
        lines.append(f"Arm {a}: overall detection {d['detected']}/{d['n_corrupted']} = "
                     f"{d['overall_detection_rate']:.4f}; false-positive rate {d['false_positive_rate']:.4f}")
        for cls, c in d["by_class"].items():
            lines.append(f"    {cls:28s} n={c['n']:3d} flagged={c['flagged']:3d} rate={c['rate']:.4f}")
    bc = report["agreement_B_vs_C"]
    lines.append(f"B vs C: flag disagreements={report['flag_disagreements_B_vs_C']}; compared={bc['n_compared']}; "
                 f"max rel diff candidate={bc['max_rel_diff_candidate']!r}; reference={bc['max_rel_diff_reference']!r}")
    ab = report["agreement_A_vs_B"]
    lines.append(f"A vs B: flag agreement fraction={ab['flag_agreement_fraction']:.4f}; compared={ab['n_compared']}; "
                 f"max rel diff candidate={ab['max_rel_diff_candidate']!r}")
    lines.append(f"NULL B-vs-C result: {report['null_B_vs_C']}")
    return "\n".join(lines)


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SEED
    n = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_TRIALS
    rep = run_three_arm_benchmark(seed, n)
    if "--json" in sys.argv:
        print(json.dumps(rep, indent=2, default=str))
    else:
        print(summary_text(rep))
