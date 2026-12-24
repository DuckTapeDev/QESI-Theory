#!/usr/bin/env python3
"""Nyx independent M0/A0 computational baseline for QESI (Track A reference units).

Written from scratch by GrokBot (Nyx) for Priority 1. Standard library only.

Scope and scientific status
--------------------------
* The reference triad chi_ref = 1/f_ref, lambda_ref = c*chi_ref, eps_ref = h/chi_ref
  is a set of DECLARED REFERENCE UNITS derived from one ordinary reference
  frequency f_ref (Hz). It is NOT a set of dynamical fields and carries no
  physical dynamics.
* SI <-> QESI conversions implemented here are exact algebraic unit conversions
  (up to IEEE-754 rounding). They are NOT an accuracy gain and NOT new physics.
* Planck-scale quantities are ordinary definitions of established physics; the
  2*pi relation between h/t_P and E_P is an algebraic identity (D, descriptive).
* Special-relativistic checks are textbook kinematics (D, descriptive).

Conventions (kept explicitly distinct)
--------------------------------------
* h (Planck constant) vs hbar = h/(2*pi).
* ordinary frequency f (Hz, cycles/s) vs angular frequency omega = 2*pi*f (rad/s).
  h*f == hbar*omega.
* coordinate time (frame-dependent elapsed time Delta t) vs proper time
  (elapsed time along a worldline, Delta tau).
* reference frame vs worldline.

Exception contract (tested)
---------------------------
* TypeError: the input is not a real number in the strict sense used here, i.e.
  it is a bool, or not an instance of int or float (str, None, complex,
  decimal.Decimal, fractions.Fraction, numpy-like objects, ...).
* ValueError: the input is a real int/float but is invalid: NaN, +/-inf, <= 0
  where positivity is required, |v| >= c for velocities, an int too large to
  convert to float, an overflow/underflow to a non-finite or zero result, a
  result below the smallest positive normal float, or a directly constructed
  ReferenceTriad whose fields are algebraically inconsistent.
* No validation relies on `assert`, so behaviour is identical under python -O.
"""

from __future__ import annotations

import math
import platform
import sys
from dataclasses import dataclass
from typing import Final, Sequence, Tuple

# --- Constants -------------------------------------------------------------
C_EXACT: Final[float] = 299_792_458.0            # m/s, exact (2019 SI)
H_EXACT: Final[float] = 6.62607015e-34           # J s, exact (2019 SI)
HBAR_EXACT: Final[float] = H_EXACT / (2.0 * math.pi)  # J s
G_CODATA: Final[float] = 6.67430e-11             # m^3 kg^-1 s^-2, CODATA 2018/2022
G_REL_UNCERTAINTY: Final[float] = 2.2e-5          # relative standard uncertainty of G

# Historical Quantel claims, preserved verbatim as recorded (not altered).
HISTORICAL_QUANTEL_H_J: Final[float] = 1.229e10   # J, recorded as h/chi
HISTORICAL_QUANTEL_HBAR_J: Final[float] = 1.956e9  # J, recorded as hbar/chi
HISTORICAL_CHI_S: Final[float] = 5.391e-44       # s

MIN_NORMAL: Final[float] = sys.float_info.min    # smallest positive normal double
CONSISTENCY_RTOL: Final[float] = 1e-12

# Representable ordinary-frequency domain for the triad (all results normal floats):
#   lower: eps_ref = h*f must stay normal      -> f >= min normal / h
#          (this is stricter than the lambda_ref = c/f overflow bound c/float_max)
#   upper: chi_ref = 1/f must stay normal      -> f <= 1 / min normal
F_REF_MIN_HZ: Final[float] = MIN_NORMAL / H_EXACT
F_REF_MAX_HZ: Final[float] = 1.0 / MIN_NORMAL


# --- Validation helpers ------------------------------------------------------
def require_real(value: object, name: str) -> float:
    """Return value as float; TypeError for bool/non int/float; ValueError for
    non-finite values or ints too large for float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real int or float (bool excluded), got {type(value).__name__}")
    try:
        x = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} is too large to represent as a finite float") from exc
    if not math.isfinite(x):
        raise ValueError(f"{name} must be finite, got {x!r}")
    return x


def require_positive_real(value: object, name: str) -> float:
    x = require_real(value, name)
    if x <= 0.0:
        raise ValueError(f"{name} must be positive, got {x!r}")
    return x


def _require_normal_positive(x: float, name: str) -> float:
    if not math.isfinite(x) or x < MIN_NORMAL:
        raise ValueError(f"{name} is outside the normal representable range (got {x!r})")
    return x


def _close(a: float, b: float, rtol: float) -> bool:
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= rtol * max(abs(a), abs(b))


# --- Frequency conventions ---------------------------------------------------
def angular_frequency(f_hz: object) -> float:
    """omega = 2*pi*f for ordinary frequency f (Hz)."""
    f = require_positive_real(f_hz, "frequency")
    return _require_normal_positive(2.0 * math.pi * f, "angular frequency")


def ordinary_frequency(omega_rad_s: object) -> float:
    """f = omega/(2*pi) for angular frequency omega (rad/s)."""
    w = require_positive_real(omega_rad_s, "angular frequency")
    return _require_normal_positive(w / (2.0 * math.pi), "frequency")


def photon_energy_from_ordinary_frequency(f_hz: object) -> float:
    """E = h*f (ordinary frequency)."""
    f = require_positive_real(f_hz, "frequency")
    return _require_normal_positive(H_EXACT * f, "energy")


def photon_energy_from_angular_frequency(omega_rad_s: object) -> float:
    """E = hbar*omega (angular frequency); equals h*f for omega = 2*pi*f."""
    w = require_positive_real(omega_rad_s, "angular frequency")
    return _require_normal_positive(HBAR_EXACT * w, "energy")


# --- Reference triad ---------------------------------------------------------
@dataclass(frozen=True)
class ReferenceTriad:
    """Declared QESI reference units for one ordinary reference frequency.

    chi_ref [s], lambda_ref [m], eps_ref [J], f_ref [Hz]. These are reference
    units, NOT dynamical fields. Direct construction validates finiteness,
    positivity and internal algebraic consistency:
        chi_ref * f_ref == 1,  lambda_ref == c*chi_ref,  eps_ref == h*f_ref
    within relative tolerance CONSISTENCY_RTOL.
    """

    chi_ref: float
    lambda_ref: float
    eps_ref: float
    f_ref: float

    def __post_init__(self) -> None:
        vals = {
            "chi_ref": self.chi_ref,
            "lambda_ref": self.lambda_ref,
            "eps_ref": self.eps_ref,
            "f_ref": self.f_ref,
        }
        checked = {}
        for name, v in vals.items():
            checked[name] = require_positive_real(v, name)
            _require_normal_positive(checked[name], name)
        chi, lam, eps, f = (checked[k] for k in ("chi_ref", "lambda_ref", "eps_ref", "f_ref"))
        if not _close(chi * f, 1.0, CONSISTENCY_RTOL):
            raise ValueError(f"inconsistent triad: chi_ref*f_ref = {chi * f!r}, expected 1")
        if not _close(lam, C_EXACT * chi, CONSISTENCY_RTOL):
            raise ValueError(f"inconsistent triad: lambda_ref = {lam!r}, expected c*chi_ref = {C_EXACT * chi!r}")
        if not _close(eps, H_EXACT * f, CONSISTENCY_RTOL):
            raise ValueError(f"inconsistent triad: eps_ref = {eps!r}, expected h*f_ref = {H_EXACT * f!r}")
        # normalise stored values to float (e.g. ints)
        for name, v in checked.items():
            object.__setattr__(self, name, v)

    @property
    def omega_ref(self) -> float:
        """Angular reference frequency 2*pi*f_ref (rad/s)."""
        return angular_frequency(self.f_ref)


def triad_from_frequency(f_ref: object) -> ReferenceTriad:
    f = require_positive_real(f_ref, "f_ref")
    chi = 1.0 / f
    lam = C_EXACT * chi
    eps = H_EXACT * f
    for name, v in (("chi_ref", chi), ("lambda_ref", lam), ("eps_ref", eps)):
        _require_normal_positive(v, name)
    return ReferenceTriad(chi_ref=chi, lambda_ref=lam, eps_ref=eps, f_ref=f)


def triad_from_chronon(chi_ref: object) -> ReferenceTriad:
    chi = require_positive_real(chi_ref, "chi_ref")
    f = 1.0 / chi
    _require_normal_positive(f, "f_ref")
    return triad_from_frequency(f)


# --- SI <-> QESI unit conversion (algebraic; NOT an accuracy gain) -----------
_DIMENSIONS = ("time", "length", "energy")


def _unit_for(triad: ReferenceTriad, dimension: str) -> float:
    if not isinstance(triad, ReferenceTriad):
        raise TypeError("triad must be a ReferenceTriad")
    if dimension == "time":
        return triad.chi_ref
    if dimension == "length":
        return triad.lambda_ref
    if dimension == "energy":
        return triad.eps_ref
    raise ValueError(f"dimension must be one of {_DIMENSIONS}, got {dimension!r}")


def si_to_qesi(value_si: object, triad: ReferenceTriad, dimension: str) -> float:
    """Express an SI value as a dimensionless multiple of the reference unit.

    time: t/chi_ref, length: L/lambda_ref, energy: E/eps_ref.
    Signed values are allowed (e.g. signed intervals); zero is allowed.
    Pure unit conversion: no accuracy gain, no new physics.
    """
    unit = _unit_for(triad, dimension)
    x = require_real(value_si, "value_si")
    q = x / unit
    if not math.isfinite(q):
        raise ValueError("SI->QESI conversion overflowed to a non-finite value")
    if x != 0.0 and q == 0.0:
        raise ValueError("SI->QESI conversion underflowed to zero")
    return q


def qesi_to_si(value_qesi: object, triad: ReferenceTriad, dimension: str) -> float:
    """Inverse of si_to_qesi: multiply the dimensionless multiple by the unit."""
    unit = _unit_for(triad, dimension)
    q = require_real(value_qesi, "value_qesi")
    x = q * unit
    if not math.isfinite(x):
        raise ValueError("QESI->SI conversion overflowed to a non-finite value")
    if q != 0.0 and x == 0.0:
        raise ValueError("QESI->SI conversion underflowed to zero")
    return x


# --- Planck scale and historical reconciliation ------------------------------
def planck_time(g: object = G_CODATA) -> float:
    """t_P = sqrt(hbar*G/c^5) [s]."""
    gg = require_positive_real(g, "G")
    return math.sqrt(HBAR_EXACT * gg / C_EXACT**5)


def planck_energy(g: object = G_CODATA) -> float:
    """E_P = sqrt(hbar*c^5/G) [J]."""
    gg = require_positive_real(g, "G")
    return math.sqrt(HBAR_EXACT * C_EXACT**5 / gg)


def planck_two_pi_check() -> dict:
    tp, ep = planck_time(), planck_energy()
    ratio = (H_EXACT / tp) / ep
    return {
        "t_P_s": tp,
        "E_P_J": ep,
        "h_over_tP_J": H_EXACT / tp,
        "hbar_over_tP_J": HBAR_EXACT / tp,
        "ratio_h_over_tP_to_EP": ratio,
        "two_pi": 2.0 * math.pi,
        "relative_deviation_from_two_pi": abs(ratio - 2.0 * math.pi) / (2.0 * math.pi),
        "relative_deviation_h_over_EP_vs_2pi_tP": abs(H_EXACT / ep - 2.0 * math.pi * tp) / (2.0 * math.pi * tp),
        "t_P_relative_uncertainty_from_G": 0.5 * G_REL_UNCERTAINTY,
        "E_P_relative_uncertainty_from_G": 0.5 * G_REL_UNCERTAINTY,
    }


def _rounding_half_width(recorded: float, significant_digits: int) -> float:
    """Half-unit in the last recorded significant digit (absolute)."""
    exponent = math.floor(math.log10(abs(recorded)))
    return 0.5 * 10.0 ** (exponent - significant_digits + 1)


def historical_quantel_reconciliation(chi_s: object = HISTORICAL_CHI_S) -> dict:
    """Compare recorded historical Quantel values with h/chi and hbar/chi.

    Rounding model: recorded chi has 4 significant digits (half-width 5e-48 s),
    recorded 1.229e10 and 1.956e9 have 4 significant digits each. G uncertainty
    contributes 0.5*u_r(G) to t_P only (the recorded chi is a literal input).
    """
    chi = require_positive_real(chi_s, "chi")
    h_over_chi = H_EXACT / chi
    hbar_over_chi = HBAR_EXACT / chi
    tp = planck_time()
    chi_half = _rounding_half_width(HISTORICAL_CHI_S, 4) if chi == HISTORICAL_CHI_S else 0.0
    rel_chi_round = chi_half / chi
    return {
        "chi_s": chi,
        "h_over_chi_J": h_over_chi,
        "hbar_over_chi_J": hbar_over_chi,
        "recorded_h_claim_J": HISTORICAL_QUANTEL_H_J,
        "recorded_hbar_claim_J": HISTORICAL_QUANTEL_HBAR_J,
        "relative_difference_h_claim": (h_over_chi - HISTORICAL_QUANTEL_H_J) / HISTORICAL_QUANTEL_H_J,
        "relative_difference_hbar_claim": (hbar_over_chi - HISTORICAL_QUANTEL_HBAR_J) / HISTORICAL_QUANTEL_HBAR_J,
        "h_claim_rounding_half_width_relative": _rounding_half_width(HISTORICAL_QUANTEL_H_J, 4) / HISTORICAL_QUANTEL_H_J,
        "hbar_claim_rounding_half_width_relative": _rounding_half_width(HISTORICAL_QUANTEL_HBAR_J, 4) / HISTORICAL_QUANTEL_HBAR_J,
        "chi_rounding_half_width_relative": rel_chi_round,
        "ratio_h_claim_to_hbar_claim": HISTORICAL_QUANTEL_H_J / HISTORICAL_QUANTEL_HBAR_J,
        "t_P_s": tp,
        "relative_difference_tP_vs_recorded_chi": (tp - chi) / chi,
        "E_P_J": planck_energy(),
        "relative_difference_EP_vs_recorded_hbar_claim": (planck_energy() - HISTORICAL_QUANTEL_HBAR_J) / HISTORICAL_QUANTEL_HBAR_J,
    }


# --- Special-relativistic M0 kinematics --------------------------------------
def require_subluminal_velocity(v: object, name: str = "velocity") -> float:
    x = require_real(v, name)
    if abs(x) >= C_EXACT:
        raise ValueError(f"{name} must satisfy |v| < c, got {x!r} m/s")
    return x


def lorentz_boost_composition(v1: object, v2: object) -> float:
    """Collinear velocity composition (v1+v2)/(1+v1*v2/c^2)."""
    a = require_subluminal_velocity(v1, "v1")
    b = require_subluminal_velocity(v2, "v2")
    denom = 1.0 + (a / C_EXACT) * (b / C_EXACT)
    return (a + b) / denom


def rapidity(v: object) -> float:
    x = require_subluminal_velocity(v)
    return math.atanh(x / C_EXACT)


def rapidity_composition(v1: object, v2: object) -> float:
    """c*tanh(atanh(v1/c) + atanh(v2/c))."""
    return C_EXACT * math.tanh(rapidity(v1) + rapidity(v2))


def lorentz_factor(v: object) -> float:
    x = require_subluminal_velocity(v)
    beta = x / C_EXACT
    # use 1-beta^2 = (1-beta)(1+beta) for accuracy near |beta| -> 1
    return 1.0 / math.sqrt((1.0 - beta) * (1.0 + beta))


def proper_time_segment(delta_t_coord: object, v: object) -> float:
    """Proper time along one inertial segment: Delta tau = Delta t*sqrt(1-v^2/c^2).

    delta_t_coord is the coordinate-time duration in the chosen inertial frame.
    """
    dt = require_real(delta_t_coord, "delta_t_coord")
    if dt < 0.0:
        raise ValueError("delta_t_coord must be >= 0 (future-directed segment)")
    return dt / lorentz_factor(v)


def proper_time_worldline(segments: Sequence[Tuple[object, object]]) -> float:
    """Proper time along a piecewise-inertial worldline [(dt_i, v_i), ...]."""
    if isinstance(segments, (str, bytes)) or not isinstance(segments, Sequence):
        raise TypeError("segments must be a sequence of (delta_t_coord, v) pairs")
    if len(segments) == 0:
        raise ValueError("worldline must contain at least one segment")
    total = 0.0
    for i, seg in enumerate(segments):
        if not isinstance(seg, (tuple, list)) or len(seg) != 2:
            raise TypeError(f"segment {i} must be a (delta_t_coord, v) pair")
        total += proper_time_segment(seg[0], seg[1])
    return total


def coordinate_time_worldline(segments: Sequence[Tuple[object, object]]) -> float:
    """Total coordinate time in the chosen frame, sum of segment durations."""
    proper_time_worldline(segments)  # reuse validation
    return float(sum(require_real(seg[0], "delta_t_coord") for seg in segments))


def environment_record() -> dict:
    return {
        "python_version": sys.version.split()[0],
        "python_implementation": platform.python_implementation(),
        "optimize_flag": sys.flags.optimize,
        "platform": platform.platform(),
        "machine": platform.machine(),
    }


def _demo() -> None:
    t = triad_from_frequency(5.0e14)
    print("Nyx independent M0/A0 baseline (reference units, not dynamical fields)")
    print(f"  f_ref={t.f_ref:.6e} Hz chi_ref={t.chi_ref:.6e} s lambda_ref={t.lambda_ref:.6e} m eps_ref={t.eps_ref:.6e} J")
    for k, v in planck_two_pi_check().items():
        print(f"  {k}: {v!r}")
    for k, v in historical_quantel_reconciliation().items():
        print(f"  {k}: {v!r}")
    print(f"  environment: {environment_record()}")


if __name__ == "__main__":
    _demo()
