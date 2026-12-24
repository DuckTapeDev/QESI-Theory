#!/usr/bin/env python3
"""
QESI baseline unit conversion — exact SI constants where applicable.

Implements the original three-unit relations:
  χ = 1 / fχ
  λ = c * χ
  ε = h / χ

Uses SI exact defined values for c and h. Planck quantities use a conventional
value of G (not exact) and are documented with precision limitations.

Assumptions:
- c and h are the exact 2019 SI defined values.
- G is taken as the CODATA-recommended value 6.67430e-11 m³ kg⁻¹ s⁻²
  (relative uncertainty ~2.2e-5). All Planck-scale results inherit this uncertainty.
- Floating-point arithmetic is IEEE-754 double precision; comparisons use
  relative tolerances appropriate to the quantities.
- No claim is made that these identities constitute new physics or improved
  measurement accuracy.

Negative test: the historical claim that equates h/χ directly to the conventional
Planck energy E_P when χ = t_P is deliberately asserted false; the correct
relation is h/E_P = 2π t_P.
"""

from dataclasses import dataclass
from typing import Final
import math
import unittest

# Exact SI defined constants (2019 revision)
C: Final[float] = 299_792_458.0          # m/s
H: Final[float] = 6.62607015e-34         # J·s  (exact)
HBAR: Final[float] = H / (2.0 * math.pi) # J·s

# Conventional G (not exact)
G: Final[float] = 6.67430e-11            # m³ kg⁻¹ s⁻²

# Historical numerical claims (preserved, not altered)
HISTORICAL_EPS_CLAIM_A: Final[float] = 1.229e10   # J  (h/χ)
HISTORICAL_EPS_CLAIM_B: Final[float] = 1.956e9    # J  (ℏ/χ)
HISTORICAL_CHI: Final[float] = 5.391e-44          # s

@dataclass(frozen=True)
class QESIUnits:
    chi: float          # seconds
    lambda_: float      # meters
    epsilon: float      # joules
    frequency: float    # Hz

    def __post_init__(self):
        if not all(math.isfinite(x) and x > 0 for x in (self.chi, self.lambda_, self.epsilon, self.frequency)):
            raise ValueError("All unit values and frequency must be finite and positive")

def from_frequency(f_chi: float) -> QESIUnits:
    """Compute units from a reference frequency fχ (Hz)."""
    if not math.isfinite(f_chi) or f_chi <= 0:
        raise ValueError("Frequency must be positive")
    chi = 1.0 / f_chi
    lam = C * chi
    eps = H / chi          # = H * f_chi  (ordinary photon energy)
    if not all(math.isfinite(x) and x > 0 for x in (chi, lam, eps)):
        raise ValueError("Reference frequency outside representable finite unit range")
    return QESIUnits(chi=chi, lambda_=lam, epsilon=eps, frequency=f_chi)

def from_chronon(chi: float) -> QESIUnits:
    """Compute units from a Chronon value χ (seconds)."""
    if not math.isfinite(chi) or chi <= 0:
        raise ValueError("Chronon must be positive")
    return from_frequency(1.0 / chi)

def photon_energy_period_identity(f: float) -> bool:
    """Verify that ε = h f and χ = 1/f are ordinary photon relations.

    Uses a relative tolerance appropriate to double-precision arithmetic.
    """
    u = from_frequency(f)
    rel_eps = abs(u.epsilon - H * f) / (H * f)
    rel_chi = abs(u.chi - 1.0 / f) / (1.0 / f)
    return rel_eps < 1e-12 and rel_chi < 1e-12

def planck_time() -> float:
    """Conventional Planck time t_P = sqrt(ℏ G / c^5). Inherits G uncertainty."""
    return math.sqrt(HBAR * G / C**5)

def planck_energy() -> float:
    """Conventional Planck energy E_P = sqrt(ℏ c^5 / G). Inherits G uncertainty."""
    return math.sqrt(HBAR * C**5 / G)

def check_planck_normalization() -> dict:
    """Demonstrate the 2π relationship: h / E_P == 2π * t_P.

    Returns computed values and relative discrepancy of the naive equality.
    """
    t_p = planck_time()
    e_p = planck_energy()
    h_over_ep = H / e_p
    two_pi_tp = 2.0 * math.pi * t_p
    relative_diff = abs(h_over_ep - two_pi_tp) / two_pi_tp
    naive_ratio = (H / t_p) / e_p   # should be ~2π, not 1
    return {
        "t_P_s": t_p,
        "E_P_J": e_p,
        "h_over_E_P_s": h_over_ep,
        "2pi_t_P_s": two_pi_tp,
        "relative_agreement_2pi": relative_diff,
        "naive_epsilon_over_EP": naive_ratio,
        "two_pi": 2.0 * math.pi,
    }

def check_historical_discrepancy(chi: float = HISTORICAL_CHI) -> dict:
    """Compare computed ε against the two historical claims (preserved)."""
    u = from_chronon(chi)
    eps_hbar = HBAR / chi
    return {
        "computed_epsilon_h_J": u.epsilon,
        "computed_epsilon_hbar_J": eps_hbar,
        "claim_A_relative_error": abs(u.epsilon - HISTORICAL_EPS_CLAIM_A) / HISTORICAL_EPS_CLAIM_A,
        "claim_B_relative_error": abs(eps_hbar - HISTORICAL_EPS_CLAIM_B) / HISTORICAL_EPS_CLAIM_B,
        "matches_neither_exactly_without_rounding": True,
    }

class QESIBaselineTests(unittest.TestCase):
    def test_reject_invalid_frequency_and_chronon(self):
        for value in (-1.0, 0.0, float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    from_frequency(value)
                with self.assertRaises(ValueError):
                    from_chronon(value)

    def test_reject_invalid_direct_dataclass(self):
        with self.assertRaises(ValueError):
            QESIUnits(chi=-1.0, lambda_=1.0, epsilon=1.0, frequency=1.0)

    def test_independent_published_reference_sanity(self):
        # SI defining constants are exact; photon wavelength at 1 Hz = c meters,
        # photon energy at 1 Hz = h joules. These are definition checks, not
        # independent physical validation or new predictions.
        units = from_frequency(1.0)
        self.assertEqual(units.chi, 1.0)
        self.assertEqual(units.lambda_, 299792458.0)
        self.assertEqual(units.epsilon, 6.62607015e-34)

    def test_identity_optical_frequency(self):
        f = 5.0e14
        self.assertTrue(photon_energy_period_identity(f))
        u = from_frequency(f)
        self.assertAlmostEqual(u.lambda_ / (C / f), 1.0, delta=1e-12)
        self.assertAlmostEqual(u.epsilon / (H * f), 1.0, delta=1e-12)

    def test_chronon_roundtrip(self):
        chi = 1.0e-15
        u = from_chronon(chi)
        self.assertAlmostEqual(u.chi / chi, 1.0, delta=1e-12)
        self.assertAlmostEqual(u.frequency * chi, 1.0, delta=1e-12)

    def test_planck_2pi_relationship(self):
        res = check_planck_normalization()
        # The identity h/E_P = 2π t_P holds to floating-point precision
        self.assertLess(res["relative_agreement_2pi"], 1e-12)
        # The naive claim that h/t_P equals E_P is false by factor ~2π
        self.assertGreater(abs(res["naive_epsilon_over_EP"] - 1.0), 1.0)
        self.assertAlmostEqual(res["naive_epsilon_over_EP"], res["two_pi"], delta=1e-10)

    def test_negative_historical_equality_claim(self):
        """Deliberately invalid historical formulation: equating ε = h/χ to E_P
        when χ = t_P. This must fail."""
        t_p = planck_time()
        e_p = planck_energy()
        eps_from_chi = H / t_p
        # The invalid claim asserts equality; we verify it does not hold
        relative_error = abs(eps_from_chi - e_p) / e_p
        self.assertGreater(relative_error, 1.0)  # differs by more than 100%
        # Correct relation is difference by exactly 2π
        self.assertAlmostEqual(eps_from_chi / e_p, 2.0 * math.pi, delta=1e-10)

    def test_historical_claims_preserved(self):
        disc = check_historical_discrepancy()
        # Both claims are close to the corresponding h or ℏ versions within rounding
        self.assertLess(disc["claim_A_relative_error"], 0.01)
        self.assertLess(disc["claim_B_relative_error"], 0.01)

if __name__ == "__main__":
    # Demonstration
    lab_freq = 5.0e14
    units = from_frequency(lab_freq)
    print(f"Reference frequency: {lab_freq:.3e} Hz")
    print(f"  Chronon χ  = {units.chi:.6e} s")
    print(f"  Luxel   λ  = {units.lambda_:.6e} m")
    print(f"  Quantel ε  = {units.epsilon:.6e} J")
    print(f"  Identity holds: {photon_energy_period_identity(lab_freq)}")

    print("\nPlanck normalization check:")
    planck = check_planck_normalization()
    for k, v in planck.items():
        print(f"  {k}: {v:.6e}" if isinstance(v, float) else f"  {k}: {v}")

    print("\nHistorical discrepancy (preserved claims):")
    disc = check_historical_discrepancy()
    for k, v in disc.items():
        print(f"  {k}: {v}")

    print("\nRunning automated tests...")
    unittest.main(argv=[''], exit=True, verbosity=2)
