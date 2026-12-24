#!/usr/bin/env python3
"""Track A — Milestone A1: operational measurement contract, SI<->QESI interoperability,
linear covariance propagation, and a weak-field relativistic clock baseline.

Author: GrokBot (Nyx), Computational Research Lead. Standard library only.

Scientific status
-----------------
* Track A only. The QESI reference triad chi_ref = 1/f_ref, lambda_ref = c*chi_ref,
  eps_ref = h/chi_ref is a set of DECLARED REFERENCE UNITS derived from one ordinary
  reference frequency f_ref (Hz). It is not a set of dynamical fields.
* SI <-> QESI conversion is an exact linear change of units (up to IEEE-754 rounding).
  It does not add information, accuracy, or physics. No accuracy-gain claim is made.
* The clock baseline is textbook weak-field general relativity / special relativity
  (D, descriptive). No QESI-specific correction is applied (Q-007 not approved).
* Q-006 (h vs hbar reference convention) is OPEN. Every record must DECLARE a
  PlanckConvention; this module never silently chooses one.

Conventions kept explicitly distinct
------------------------------------
* h vs hbar = h/(2*pi); ordinary frequency f (Hz) vs angular frequency omega = 2*pi*f.
  Consistent pairings give the same energy: h*f == hbar*omega. Mixing them (h*omega or
  hbar*f) produces a factor 2*pi error.
* proper time (along a worldline) vs coordinate time scales (TT, TCG, TCB, TAI, UTC).
* reference frame vs worldline_id.
* measurement uncertainty vs model error (records carry only the declared standard
  uncertainty; model error must be ledgered separately by the caller).

Exception contract (identical under python -O; no `assert` is used)
-------------------------------------------------------------------
* TypeError: wrong Python type, including bool where a real number, integer, string or
  enum is expected; non-enum values where an enum is required.
* ValueError: right type but invalid content: NaN, +/-inf, non-positive uncertainty or
  scale, negative variance, non-symmetric or non-PSD covariance, empty/placeholder
  strings, invalid enum combinations, inconsistent QESI reference frequency, results
  outside the normal floating-point range, unapproved coherence coupling.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Final, Optional, Sequence, Tuple

__all__ = [
    "Dimension", "TimeScale", "ReferenceFrame", "PlanckConvention", "FrequencyKind",
    "Provenance", "CoherenceMetadata", "MeasurementRecord", "QESIReferenceTriad",
    "triad_from_frequency", "scale_for_dimension", "convert_record_to_qesi",
    "convert_record_to_si", "is_symmetric", "is_positive_semidefinite",
    "propagate_linear_covariance", "uncertainty_from_covariance", "ClockEnvironment",
    "CLOCK_ENVIRONMENTS", "fractional_frequency_shift", "ClockPrediction",
    "clock_fractional_rate_difference", "PhotonEnergy", "photon_energy",
    "photon_energy_as_declared",
]

C_EXACT: Final[float] = 299_792_458.0                 # m/s, exact SI (2019)
H_EXACT: Final[float] = 6.62607015e-34                # J s, exact SI (2019)
HBAR_EXACT: Final[float] = H_EXACT / (2.0 * math.pi)  # J s
TWO_PI: Final[float] = 2.0 * math.pi
MIN_NORMAL: Final[float] = sys.float_info.min

PLACEHOLDER_TOKENS: Final[frozenset] = frozenset({
    "", "tbd", "todo", "unknown", "placeholder", "n/a", "na", "none", "null",
    "example", "?", "-", "xxx", "missing", "unspecified",
})


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------
def require_real(value: object, name: str) -> float:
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
        raise ValueError(f"{name} must be > 0, got {x!r}")
    return x


def require_nonnegative_real(value: object, name: str) -> float:
    x = require_real(value, name)
    if x < 0.0:
        raise ValueError(f"{name} must be >= 0, got {x!r}")
    return x


def require_text(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    stripped = value.strip()
    if stripped.lower() in PLACEHOLDER_TOKENS:
        raise ValueError(f"{name} must be a substantive string, got placeholder {value!r}")
    return value


def require_enum(value: object, enum_cls: type, name: str):
    if not isinstance(value, enum_cls):
        raise TypeError(f"{name} must be a {enum_cls.__name__} member, got {type(value).__name__}")
    return value


def _normal_or_zero(x: float, name: str) -> float:
    if not math.isfinite(x):
        raise ValueError(f"{name} overflowed to a non-finite value")
    if x != 0.0 and abs(x) < MIN_NORMAL:
        raise ValueError(f"{name} underflowed below the smallest positive normal float ({x!r})")
    return x


# ---------------------------------------------------------------------------
# Controlled vocabularies
# ---------------------------------------------------------------------------
class Dimension(Enum):
    TIME = "time"
    LENGTH = "length"
    ENERGY = "energy"
    FREQUENCY = "frequency"
    DIMENSIONLESS = "dimensionless"


class TimeScale(Enum):
    """Coordinate time scales vs proper time. PROPER_TIME is elapsed time along a
    worldline and is NOT a coordinate time scale."""
    TT = "TT"
    TCG = "TCG"
    TCB = "TCB"
    TAI = "TAI"
    UTC = "UTC"
    PROPER_TIME = "proper_time"

    @property
    def is_proper_time(self) -> bool:
        return self is TimeScale.PROPER_TIME


class ReferenceFrame(Enum):
    GCRS = "GCRS"                    # Geocentric Celestial Reference System (Earth)
    BCRS = "BCRS"                    # Barycentric Celestial Reference System (Solar System)
    SELENOCENTRIC = "SELENOCENTRIC"  # Moon-centred
    AREOCENTRIC = "AREOCENTRIC"      # Mars-centred
    LOCAL_INERTIAL = "LOCAL_INERTIAL"


class PlanckConvention(Enum):
    """Q-006 is OPEN. Records must declare which pairing they use.
    H_ORDINARY_FREQ:   eps = h * f      (f ordinary frequency, Hz)
    HBAR_ANGULAR_FREQ: eps = hbar * omega (omega angular frequency, rad/s)
    With omega = 2*pi*f the two consistent pairings agree exactly."""
    H_ORDINARY_FREQ = "h*f"
    HBAR_ANGULAR_FREQ = "hbar*omega"


class FrequencyKind(Enum):
    ORDINARY = "ordinary_f"
    ANGULAR = "angular_omega"


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Provenance:
    instrument: str
    calibration: str
    timestamp: str

    def __post_init__(self) -> None:
        require_text(self.instrument, "provenance.instrument")
        require_text(self.calibration, "provenance.calibration")
        require_text(self.timestamp, "provenance.timestamp")


@dataclass(frozen=True)
class CoherenceMetadata:
    """Coherence is METADATA ONLY (AGENTS.md; Q-007 not approved).

    coupling_authorized defaults to False. Setting it True is refused: no coherence
    coupling to a physical quantity is authorized in Track A."""
    definition: str
    observation_window_s: float
    estimator: str
    value: float
    coupling_authorized: bool = False

    def __post_init__(self) -> None:
        require_text(self.definition, "coherence.definition")
        require_positive_real(self.observation_window_s, "coherence.observation_window_s")
        require_text(self.estimator, "coherence.estimator")
        v = require_real(self.value, "coherence.value")
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"coherence.value must lie in [0, 1], got {v!r}")
        if not isinstance(self.coupling_authorized, bool):
            raise TypeError("coherence.coupling_authorized must be a bool")
        if self.coupling_authorized:
            raise ValueError("coherence coupling is not authorized (Q-007); coherence is metadata only")

    def apply_to_value(self, value: object) -> float:
        """Refuses: coherence metadata may never modify a physical value."""
        raise ValueError("coherence is metadata only; applying it to a physical value is not authorized (Q-007)")


@dataclass(frozen=True)
class MeasurementRecord:
    measurand: str
    operational_definition: str
    value: float
    standard_uncertainty: float
    dimension: Dimension
    unit_system: str
    reference_frequency_hz: Optional[float]
    planck_convention: PlanckConvention
    reference_frame: ReferenceFrame
    time_scale: TimeScale
    worldline_id: str
    environment: str
    provenance: Provenance
    coherence: Optional[CoherenceMetadata] = None

    def __post_init__(self) -> None:
        require_text(self.measurand, "measurand")
        require_text(self.operational_definition, "operational_definition")
        require_real(self.value, "value")
        require_positive_real(self.standard_uncertainty, "standard_uncertainty")
        require_enum(self.dimension, Dimension, "dimension")
        if not isinstance(self.unit_system, str):
            raise TypeError(f"unit_system must be a str, got {type(self.unit_system).__name__}")
        if self.unit_system not in ("SI", "QESI"):
            raise ValueError(f"unit_system must be 'SI' or 'QESI', got {self.unit_system!r}")
        require_enum(self.planck_convention, PlanckConvention, "planck_convention")
        require_enum(self.reference_frame, ReferenceFrame, "reference_frame")
        require_enum(self.time_scale, TimeScale, "time_scale")
        require_text(self.worldline_id, "worldline_id")
        require_text(self.environment, "environment")
        if not isinstance(self.provenance, Provenance):
            raise TypeError(f"provenance must be a Provenance record, got {type(self.provenance).__name__}")
        if self.coherence is not None and not isinstance(self.coherence, CoherenceMetadata):
            raise TypeError("coherence must be CoherenceMetadata or None")
        if self.unit_system == "QESI":
            if self.reference_frequency_hz is None:
                raise ValueError("QESI records must declare reference_frequency_hz")
            triad_from_frequency(self.reference_frequency_hz)  # validates range
        elif self.reference_frequency_hz is not None:
            triad_from_frequency(self.reference_frequency_hz)


# ---------------------------------------------------------------------------
# Reference triad and conversions
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class QESIReferenceTriad:
    f_ref_hz: float
    chi_ref_s: float = field(init=False)
    lambda_ref_m: float = field(init=False)
    eps_ref_j: float = field(init=False)

    def __post_init__(self) -> None:
        f = require_positive_real(self.f_ref_hz, "f_ref_hz")
        chi = 1.0 / f
        lam = C_EXACT * chi
        eps = H_EXACT * f
        for name, v in (("chi_ref", chi), ("lambda_ref", lam), ("eps_ref", eps)):
            if not math.isfinite(v) or v < MIN_NORMAL:
                raise ValueError(f"{name} for f_ref={f!r} Hz is outside the normal float range")
        object.__setattr__(self, "chi_ref_s", chi)
        object.__setattr__(self, "lambda_ref_m", lam)
        object.__setattr__(self, "eps_ref_j", eps)


def triad_from_frequency(f_ref_hz: object) -> QESIReferenceTriad:
    return QESIReferenceTriad(f_ref_hz)  # type: ignore[arg-type]


def scale_for_dimension(dimension: Dimension, f_ref_hz: float,
                        planck_convention: PlanckConvention) -> float:
    """SI value of one QESI reference unit for the given dimension.

    qesi_value = si_value / scale. Both Planck conventions give the same eps_ref when
    consistently paired (h*f_ref == hbar*2*pi*f_ref); the convention is still required
    to be declared (Q-006 open)."""
    require_enum(dimension, Dimension, "dimension")
    require_enum(planck_convention, PlanckConvention, "planck_convention")
    t = triad_from_frequency(f_ref_hz)
    if dimension is Dimension.TIME:
        return t.chi_ref_s
    if dimension is Dimension.LENGTH:
        return t.lambda_ref_m
    if dimension is Dimension.ENERGY:
        if planck_convention is PlanckConvention.H_ORDINARY_FREQ:
            return _normal_or_zero(H_EXACT * t.f_ref_hz, "eps_ref")
        omega = _normal_or_zero(TWO_PI * t.f_ref_hz, "omega_ref")
        return _normal_or_zero(HBAR_EXACT * omega, "eps_ref")
    if dimension is Dimension.FREQUENCY:
        return t.f_ref_hz
    return 1.0  # DIMENSIONLESS


_METADATA_FIELDS = (
    "measurand", "operational_definition", "dimension", "planck_convention",
    "reference_frame", "time_scale", "worldline_id", "environment", "provenance", "coherence",
)


def convert_record_to_qesi(record: MeasurementRecord, reference_frequency_hz: object,
                           planck_convention: Optional[PlanckConvention] = None) -> MeasurementRecord:
    """Express an SI record in QESI reference units. Pure unit change; all metadata preserved.

    value_qesi = value_si / scale;  sigma_qesi = sigma_si / scale."""
    if not isinstance(record, MeasurementRecord):
        raise TypeError("record must be a MeasurementRecord")
    if record.unit_system != "SI":
        raise ValueError("convert_record_to_qesi requires an SI record")
    conv = record.planck_convention if planck_convention is None else planck_convention
    require_enum(conv, PlanckConvention, "planck_convention")
    if conv is not record.planck_convention:
        raise ValueError("declared planck_convention differs from the record's convention; "
                         "conversion may not silently change conventions (Q-006)")
    scale = scale_for_dimension(record.dimension, reference_frequency_hz, conv)  # type: ignore[arg-type]
    value = _normal_or_zero(record.value / scale, "converted value")
    sigma = _normal_or_zero(record.standard_uncertainty / scale, "converted uncertainty")
    if sigma <= 0.0:
        raise ValueError("converted uncertainty underflowed to zero")
    return replace(record, value=value, standard_uncertainty=sigma, unit_system="QESI",
                   reference_frequency_hz=float(reference_frequency_hz))  # type: ignore[arg-type]


def convert_record_to_si(record: MeasurementRecord) -> MeasurementRecord:
    """Express a QESI record in SI units. value_si = value_qesi * scale; sigma scales likewise."""
    if not isinstance(record, MeasurementRecord):
        raise TypeError("record must be a MeasurementRecord")
    if record.unit_system != "QESI":
        raise ValueError("convert_record_to_si requires a QESI record")
    scale = scale_for_dimension(record.dimension, record.reference_frequency_hz, record.planck_convention)  # type: ignore[arg-type]
    value = record.value * scale
    sigma = record.standard_uncertainty * scale
    if not (math.isfinite(value) and math.isfinite(sigma)):
        raise ValueError("converted value or uncertainty overflowed")
    if record.value != 0.0:
        _normal_or_zero(value, "converted value")
    _normal_or_zero(sigma, "converted uncertainty")
    return replace(record, value=value, standard_uncertainty=sigma, unit_system="SI",
                   reference_frequency_hz=None)


def metadata_of(record: MeasurementRecord) -> tuple:
    return tuple(getattr(record, name) for name in _METADATA_FIELDS)


# ---------------------------------------------------------------------------
# Linear covariance propagation
# ---------------------------------------------------------------------------
def _as_matrix(m: object, name: str) -> list:
    if isinstance(m, (str, bytes)) or not isinstance(m, Sequence):
        raise TypeError(f"{name} must be a sequence of rows")
    rows = []
    width = None
    for i, row in enumerate(m):
        if isinstance(row, (str, bytes)) or not isinstance(row, Sequence):
            raise TypeError(f"{name} row {i} must be a sequence")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(f"{name} is ragged")
        rows.append([require_real(x, f"{name}[{i}][{j}]") for j, x in enumerate(row)])
    if not rows or not rows[0]:
        raise ValueError(f"{name} must be non-empty")
    return rows


def is_symmetric(matrix: object, rtol: float = 1e-12) -> bool:
    a = _as_matrix(matrix, "matrix")
    n = len(a)
    if any(len(r) != n for r in a):
        return False
    scale = max(abs(x) for r in a for x in r)
    for i in range(n):
        for j in range(i + 1, n):
            if abs(a[i][j] - a[j][i]) > rtol * max(scale, MIN_NORMAL):
                return False
    return True


def is_positive_semidefinite(matrix: object, rtol: float = 1e-12) -> bool:
    """PSD test by Cholesky with diagonal pivoting (pure Python).

    Repeatedly pivots the largest remaining diagonal entry to the front and eliminates.
    A symmetric matrix is PSD iff every pivot is >= 0 and, whenever a pivot is ~0, the
    remaining entries in its row/column are ~0. Tolerance is rtol * max |diag|."""
    a = _as_matrix(matrix, "matrix")
    n = len(a)
    if any(len(r) != n for r in a):
        raise ValueError("matrix must be square")
    if not is_symmetric(a):
        return False
    scale = max(abs(a[i][i]) for i in range(n))
    tol = rtol * max(scale, MIN_NORMAL)
    idx = list(range(n))
    for k in range(n):
        p = max(range(k, n), key=lambda i: a[idx[i]][idx[i]])
        idx[k], idx[p] = idx[p], idx[k]
        piv = a[idx[k]][idx[k]]
        if piv < -tol:
            return False
        if piv <= tol:
            # remaining block must be ~zero
            for i in range(k, n):
                for j in range(k, n):
                    if abs(a[idx[i]][idx[j]]) > tol:
                        return False
            return True
        for i in range(k + 1, n):
            for j in range(i, n):
                a[idx[i]][idx[j]] -= a[idx[i]][idx[k]] * a[idx[j]][idx[k]] / piv
                a[idx[j]][idx[i]] = a[idx[i]][idx[j]]
    return True


def validate_covariance(covariance: object, n: Optional[int] = None) -> list:
    cov = _as_matrix(covariance, "covariance")
    size = len(cov)
    if any(len(r) != size for r in cov):
        raise ValueError("covariance must be square")
    if n is not None and size != n:
        raise ValueError(f"covariance must be {n}x{n}, got {size}x{len(cov[0])}")
    for i in range(size):
        if cov[i][i] < 0.0:
            raise ValueError(f"covariance diagonal [{i}][{i}] is a negative variance ({cov[i][i]!r})")
    if not is_symmetric(cov):
        raise ValueError("covariance must be symmetric")
    if not is_positive_semidefinite(cov):
        raise ValueError("covariance must be positive semidefinite")
    return cov


def propagate_linear_covariance(values: Sequence[float], covariance: Sequence[Sequence[float]],
                                jacobian: Sequence[Sequence[float]]) -> Tuple[Tuple[float, ...], ...]:
    """Return J @ Sigma @ J^T for a linear map y = J x (first-order for nonlinear maps).

    Validates symmetry and positive semidefiniteness of Sigma. Note: if Sigma is
    ill-conditioned the result can have tiny negative eigenvalues from rounding; the
    output is returned as computed (not repaired)."""
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise TypeError("values must be a sequence")
    vals = [require_real(v, f"values[{i}]") for i, v in enumerate(values)]
    if not vals:
        raise ValueError("values must be non-empty")
    cov = validate_covariance(covariance, len(vals))
    jac = _as_matrix(jacobian, "jacobian")
    if len(jac[0]) != len(vals):
        raise ValueError("jacobian column count must equal len(values)")
    n = len(vals)
    m = len(jac)
    # S = Sigma @ J^T  (n x m)
    s = [[math.fsum(cov[i][k] * jac[a][k] for k in range(n)) for a in range(m)] for i in range(n)]
    out = []
    for a in range(m):
        row = []
        for b in range(m):
            row.append(math.fsum(jac[a][i] * s[i][b] for i in range(n)))
        out.append(row)
    # symmetrize rounding asymmetry
    res = tuple(tuple(0.5 * (out[a][b] + out[b][a]) for b in range(m)) for a in range(m))
    for r in res:
        for x in r:
            if not math.isfinite(x):
                raise ValueError("propagated covariance overflowed")
    return res


def uncertainty_from_covariance(covariance: Sequence[Sequence[float]], index: int = 0) -> float:
    cov = validate_covariance(covariance)
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index must be an int")
    if not 0 <= index < len(cov):
        raise ValueError("index out of range")
    return math.sqrt(cov[index][index])


# ---------------------------------------------------------------------------
# Weak-field relativistic clock baseline (standard GR/SR, no QESI correction)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ClockEnvironment:
    name: str
    body: str
    gm_m3_s2: float
    radius_m: float
    gm_external_m3_s2: float   # dominant external (e.g. solar) GM
    external_distance_m: float
    note: str

    def __post_init__(self) -> None:
        require_text(self.name, "name")
        require_positive_real(self.gm_m3_s2, "gm_m3_s2")
        require_positive_real(self.radius_m, "radius_m")
        require_nonnegative_real(self.gm_external_m3_s2, "gm_external_m3_s2")
        if self.gm_external_m3_s2 > 0:
            require_positive_real(self.external_distance_m, "external_distance_m")

    @property
    def surface_potential_magnitude(self) -> float:
        u = self.gm_m3_s2 / self.radius_m
        if self.gm_external_m3_s2 > 0:
            u += self.gm_external_m3_s2 / self.external_distance_m
        return u


# Reference values used ONLY as illustrative scenario parameters (spherical-body,
# monopole approximation). They are not ephemerides and not a validated A2 scenario set.
_GM_SUN = 1.32712440018e20
_AU = 1.495978707e11
CLOCK_ENVIRONMENTS: Final[dict] = {
    "earth": ClockEnvironment("earth", "Earth", 3.986004418e14, 6.378137e6, _GM_SUN, _AU,
                              "Earth surface; solar monopole at 1 AU"),
    "moon": ClockEnvironment("moon", "Moon", 4.9048695e12, 1.7374e6, _GM_SUN, _AU,
                             "Lunar surface; solar monopole at 1 AU"),
    "mars": ClockEnvironment("mars", "Mars", 4.282837e13, 3.3895e6, _GM_SUN, 1.523679 * _AU,
                             "Martian surface; solar monopole at 1.524 AU"),
    "deep_space": ClockEnvironment("deep_space", "Sun", _GM_SUN, 5.0 * _AU, 0.0, 0.0,
                                   "Heliocentric clock at 5 AU; solar monopole only"),
}


def fractional_frequency_shift(delta_potential_m2_s2: object, delta_v_squared_m2_s2: object) -> float:
    """Weak-field fractional rate difference of clock A relative to clock B:
        df/f = (U_A - U_B)/c^2 - (v_A^2 - v_B^2)/(2 c^2),
    where U = -Phi >= 0 is the positive gravitational potential magnitude (sign
    convention U positive). Equivalent to the task form df/f = dPhi/c^2 - dv^2/(2c^2)
    with Phi = -U. Valid only for |U|/c^2 << 1 and v << c."""
    du = require_real(delta_potential_m2_s2, "delta_potential")
    dv2 = require_real(delta_v_squared_m2_s2, "delta_v_squared")
    c2 = C_EXACT * C_EXACT
    shift = du / c2 - dv2 / (2.0 * c2)
    if abs(du) / c2 > 1e-3:
        raise ValueError("potential too deep for the weak-field approximation (|dU|/c^2 > 1e-3)")
    if abs(dv2) / c2 > 1e-2:
        raise ValueError("speed too high for the weak-field approximation")
    return shift


@dataclass(frozen=True)
class ClockPrediction:
    arm_unit_system: str
    fractional_rate_difference_si: float   # dimensionless, expressed identically in SI and QESI
    rate_difference_native: float          # clock-A frequency minus reference, in arm's units
    native_unit_scale_hz: float            # SI Hz per native unit (1.0 for SI)
    model: str = "weak-field GR + kinematic SR baseline; no QESI correction (Q-007)"


def clock_fractional_rate_difference(environment: str, height_difference_m: object,
                                     speed_a_m_s: object, speed_b_m_s: object,
                                     reference_clock_frequency_hz: object,
                                     unit_system: str = "SI",
                                     qesi_reference_frequency_hz: Optional[float] = None) -> ClockPrediction:
    """Clock A at radius R + height vs clock B at radius R of the same body.

    Phi_A - Phi_B = +GM h / (R (R + h)) (monopole, Phi = -GM/r). The physics is evaluated in SI in both
    unit systems; QESI only re-expresses the (dimensionful) rate difference in units of
    f_ref. The dimensionless fractional difference is identical by construction."""
    if not isinstance(environment, str) or environment not in CLOCK_ENVIRONMENTS:
        raise ValueError(f"environment must be one of {sorted(CLOCK_ENVIRONMENTS)}")
    env = CLOCK_ENVIRONMENTS[environment]
    h = require_real(height_difference_m, "height_difference_m")
    if env.radius_m + h <= 0.0:
        raise ValueError("clock A radius must be positive")
    va = require_real(speed_a_m_s, "speed_a_m_s")
    vb = require_real(speed_b_m_s, "speed_b_m_s")
    f0 = require_positive_real(reference_clock_frequency_hz, "reference_clock_frequency_hz")
    # Phi_A - Phi_B = -GM/(R+h) + GM/R = +GM h / (R (R+h)) > 0 for h > 0 (higher clock faster)
    du = env.gm_m3_s2 * h / (env.radius_m * (env.radius_m + h))
    shift = fractional_frequency_shift(du, va * va - vb * vb)
    if unit_system == "SI":
        scale = 1.0
    elif unit_system == "QESI":
        if qesi_reference_frequency_hz is None:
            raise ValueError("QESI unit system requires qesi_reference_frequency_hz")
        scale = triad_from_frequency(qesi_reference_frequency_hz).f_ref_hz
    else:
        raise ValueError("unit_system must be 'SI' or 'QESI'")
    native = (f0 * shift) / scale
    return ClockPrediction(unit_system, shift, native, scale)


# ---------------------------------------------------------------------------
# Photon energy under declared conventions (for h/hbar, f/omega audits)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class PhotonEnergy:
    energy_j: float
    convention: PlanckConvention
    frequency_kind: FrequencyKind


def photon_energy(frequency_value: object, frequency_kind: FrequencyKind,
                  convention: PlanckConvention) -> float:
    """Consistent evaluation: h*f for (H_ORDINARY_FREQ, ORDINARY); hbar*omega for
    (HBAR_ANGULAR_FREQ, ANGULAR). Mixed pairings raise ValueError (2*pi inconsistency)."""
    x = require_positive_real(frequency_value, "frequency_value")
    require_enum(frequency_kind, FrequencyKind, "frequency_kind")
    require_enum(convention, PlanckConvention, "convention")
    if convention is PlanckConvention.H_ORDINARY_FREQ and frequency_kind is FrequencyKind.ORDINARY:
        return H_EXACT * x
    if convention is PlanckConvention.HBAR_ANGULAR_FREQ and frequency_kind is FrequencyKind.ANGULAR:
        return HBAR_EXACT * x
    raise ValueError("convention/frequency-kind mismatch: h pairs with ordinary f, hbar with angular omega")


def photon_energy_as_declared(frequency_value: object, frequency_kind: FrequencyKind,
                              convention: PlanckConvention) -> float:
    """Literal evaluation used by UNVALIDATED pipelines: applies the declared constant to
    the supplied number regardless of whether it is f or omega. Mixed pairings silently
    produce a factor 2*pi error. Provided to model Arm A behaviour, not for use."""
    x = require_positive_real(frequency_value, "frequency_value")
    require_enum(frequency_kind, FrequencyKind, "frequency_kind")
    require_enum(convention, PlanckConvention, "convention")
    const = H_EXACT if convention is PlanckConvention.H_ORDINARY_FREQ else HBAR_EXACT
    return const * x
