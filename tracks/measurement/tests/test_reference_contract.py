"""Track A: executable algebraic/contract smoke tests, NOT physical validation."""
import math
import unittest

C = 299792458.0
H = 6.62607015e-34

def triad(frequency_hz):
    if not isinstance(frequency_hz, (int, float)) or not math.isfinite(frequency_hz) or frequency_hz <= 0:
        raise ValueError("reference frequency must be finite and positive")
    chi = 1.0 / frequency_hz
    lam = C * chi
    eps = H * frequency_hz
    if not all(math.isfinite(v) and v > 0 for v in (chi, lam, eps)):
        raise ValueError("reference frequency outside representable range")
    return chi, lam, eps

class MeasurementContractTests(unittest.TestCase):
    def test_si_definitions_at_one_hertz(self):
        self.assertEqual(triad(1.0), (1.0, C, H))

    def test_reject_invalid_frequency(self):
        for value in (0, -1, math.nan, math.inf, -math.inf, 1e-320, 1e308):
            with self.subTest(value=value), self.assertRaises(ValueError):
                triad(value)

    def test_reference_frequency_is_not_an_independent_field(self):
        for f in (1.0, 1e6, 5e14):
            chi, lam, eps = triad(f)
            self.assertAlmostEqual(lam / chi / C, 1.0, places=12)
            self.assertAlmostEqual(eps / (H * f), 1.0, places=12)

if __name__ == "__main__":
    unittest.main()
