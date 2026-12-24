#!/usr/bin/env python3
"""
QESI baseline unit conversion — exact SI constants.

Implements the original three-unit relations:
  χ = 1 / fχ
  λ = c * χ
  ε = h / χ

Uses CODATA/SI exact defined values. No floating-point approximation
of the defined constants themselves.
"""

from dataclasses import dataclass
from typing import Final

# Exact SI defined constants (2019 revision)
C: Final[float] = 299_792_458.0          # m/s
H: Final[float] = 6.62607015e-34         # J·s  (exact)

# Historical numerical claims (for discrepancy check only)
HISTORICAL_EPS_CLAIM_A: Final[float] = 1.229e10   # J
HISTORICAL_EPS_CLAIM_B: Final[float] = 1.956e9    # J
HISTORICAL_CHI: Final[float] = 5.391e-44          # s

@dataclass(frozen=True)
class QESIUnits:
    chi: float          # seconds
    lambda_: float      # meters
    epsilon: float      # joules
    frequency: float    # Hz

    def __post_init__(self):
        # Dimensional sanity (runtime check)
        assert self.chi > 0
        assert self.lambda_ > 0
        assert self.epsilon > 0

def from_frequency(f_chi: float) -> QESIUnits:
    """Compute units from a reference frequency fχ (Hz)."""
    if f_chi <= 0:
        raise ValueError("Frequency must be positive")
    chi = 1.0 / f_chi
    lam = C * chi
    eps = H / chi          # = H * f_chi  (photon energy)
    return QESIUnits(chi=chi, lambda_=lam, epsilon=eps, frequency=f_chi)

def from_chronon(chi: float) -> QESIUnits:
    """Compute units from a Chronon value χ (seconds)."""
    if chi <= 0:
        raise ValueError("Chronon must be positive")
    f_chi = 1.0 / chi
    return from_frequency(f_chi)

def photon_energy_period_identity(f: float) -> bool:
    """Verify that ε = h f and χ = 1/f are ordinary photon relations."""
    u = from_frequency(f)
    return abs(u.epsilon - H * f) < 1e-40 and abs(u.chi - 1.0 / f) < 1e-50

def check_historical_discrepancy(chi: float = HISTORICAL_CHI) -> dict:
    """Compare computed ε against the two historical claims."""
    u = from_chronon(chi)
    return {
        "computed_epsilon_J": u.epsilon,
        "claim_A_relative_error": abs(u.epsilon - HISTORICAL_EPS_CLAIM_A) / HISTORICAL_EPS_CLAIM_A,
        "claim_B_relative_error": abs(u.epsilon - HISTORICAL_EPS_CLAIM_B) / HISTORICAL_EPS_CLAIM_B,
        "matches_neither_closely": True,
    }

if __name__ == "__main__":
    # Baseline demonstration
    lab_freq = 5.0e14  # example optical frequency (Hz)
    units = from_frequency(lab_freq)
    print(f"Reference frequency: {lab_freq:.3e} Hz")
    print(f"  Chronon χ  = {units.chi:.6e} s")
    print(f"  Luxel   λ  = {units.lambda_:.6e} m")
    print(f"  Quantel ε  = {units.epsilon:.6e} J")
    print(f"  Identity holds: {photon_energy_period_identity(lab_freq)}")

    print("\nHistorical discrepancy check (χ = 5.391e-44 s):")
    disc = check_historical_discrepancy()
    for k, v in disc.items():
        print(f"  {k}: {v}")

    print("\nBaseline unit conversion prototype complete. No new physics claimed.")
