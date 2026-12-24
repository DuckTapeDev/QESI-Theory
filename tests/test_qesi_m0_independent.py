"""Tests for Nyx independent M0/A0 baseline (src/qesi_m0_independent.py).

Run from the repository root:
    python -m unittest discover -s tests -p 'test_qesi_m0_independent.py' -v
    python -O -m unittest discover -s tests -p 'test_qesi_m0_independent.py' -v

All checks are algebraic/kinematic identities or floating-point behaviour
checks. None is physical validation, an accuracy-gain claim or new physics.
No test relies on `assert` statements, so the suite is meaningful under -O.
"""

import math
import os
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import qesi_m0_independent as m  # noqa: E402

NAN, INF = float("nan"), float("inf")
NON_REAL = ["10", None, 1 + 0j, Decimal("2"), Fraction(1, 2), [1.0], (1.0,), b"1", object()]
DECADES = [10.0 ** e for e in range(-6, 31)]


class ConstantTests(unittest.TestCase):
    def test_exact_si_constants(self):
        self.assertEqual(m.C_EXACT, 299792458.0)
        self.assertEqual(m.H_EXACT, 6.62607015e-34)
        self.assertEqual(m.HBAR_EXACT, 6.62607015e-34 / (2.0 * math.pi))
        self.assertEqual(m.G_CODATA, 6.67430e-11)
        self.assertEqual(m.G_REL_UNCERTAINTY, 2.2e-5)

    def test_h_vs_hbar_and_f_vs_omega(self):
        for f in DECADES[:20]:
            with self.subTest(f=f):
                w = m.angular_frequency(f)
                self.assertAlmostEqual(w / f, 2.0 * math.pi, delta=1e-12 * 2 * math.pi)
                eh = m.photon_energy_from_ordinary_frequency(f)
                ew = m.photon_energy_from_angular_frequency(w)
                self.assertLessEqual(abs(eh - ew) / eh, 1e-15)
                self.assertAlmostEqual(m.ordinary_frequency(w) / f, 1.0, delta=1e-15)
        # h*f and hbar*omega differ if omega is wrongly treated as f (factor 2pi)
        f = 1.0e14
        wrong = m.HBAR_EXACT * f
        self.assertAlmostEqual(m.photon_energy_from_ordinary_frequency(f) / wrong, 2 * math.pi, delta=1e-12)


class ValidationTests(unittest.TestCase):
    def test_bool_rejected_with_typeerror(self):
        for b in (True, False):
            for fn in (m.triad_from_frequency, m.triad_from_chronon, m.angular_frequency,
                       m.lorentz_factor, m.rapidity):
                with self.subTest(b=b, fn=fn.__name__), self.assertRaises(TypeError):
                    fn(b)
        with self.assertRaises(TypeError):
            m.ReferenceTriad(chi_ref=True, lambda_ref=m.C_EXACT, eps_ref=m.H_EXACT, f_ref=1.0)

    def test_non_real_rejected_with_typeerror(self):
        for v in NON_REAL:
            for fn in (m.triad_from_frequency, m.triad_from_chronon):
                with self.subTest(v=repr(v), fn=fn.__name__), self.assertRaises(TypeError):
                    fn(v)
            with self.subTest(v=repr(v), fn="si_to_qesi"), self.assertRaises(TypeError):
                m.si_to_qesi(v, m.triad_from_frequency(1.0), "time")

    def test_nonfinite_and_nonpositive_rejected_with_valueerror(self):
        for v in (NAN, INF, -INF, 0.0, -0.0, -1.0, -1e-300):
            for fn in (m.triad_from_frequency, m.triad_from_chronon):
                with self.subTest(v=v, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(v)

    def test_huge_int_rejected_with_valueerror(self):
        with self.assertRaises(ValueError):
            m.triad_from_frequency(10 ** 400)
        with self.assertRaises(ValueError):
            m.triad_from_chronon(10 ** 400)

    def test_overflow_underflow_rejected(self):
        # 1/f overflows for subnormal/tiny f; h*f overflows for huge f
        for f in (1e-320, 5e-324, 1e-309):
            with self.subTest(f=f), self.assertRaises(ValueError):
                m.triad_from_frequency(f)
        for f in (1e308, 1.7e308):
            with self.subTest(f=f), self.assertRaises(ValueError):
                m.triad_from_frequency(f)
        for chi in (1e-320, 1e-309):
            with self.subTest(chi=chi), self.assertRaises(ValueError):
                m.triad_from_chronon(chi)

    def test_boundary_representable_frequencies_accepted(self):
        for f in (1e-6, 1.0, 9.19e18, 1e30, 1e300, 1e-270):
            with self.subTest(f=f):
                t = m.triad_from_frequency(f)
                self.assertTrue(math.isfinite(t.chi_ref) and t.chi_ref > 0)
        # documented domain bounds are accepted and just outside rejected
        m.triad_from_frequency(m.F_REF_MAX_HZ)
        m.triad_from_frequency(m.F_REF_MIN_HZ)
        with self.assertRaises(ValueError):
            m.triad_from_frequency(math.nextafter(m.F_REF_MAX_HZ, math.inf))
        with self.assertRaises(ValueError):
            m.triad_from_frequency(math.nextafter(m.F_REF_MIN_HZ, 0.0))

    def test_integer_inputs_accepted(self):
        t = m.triad_from_frequency(10)
        self.assertEqual(t.chi_ref, 0.1)
        self.assertIsInstance(t.f_ref, float)


class DirectConstructionTests(unittest.TestCase):
    def setUp(self):
        self.t = m.triad_from_frequency(5.0e14)

    def test_consistent_direct_construction_accepted(self):
        d = m.ReferenceTriad(self.t.chi_ref, self.t.lambda_ref, self.t.eps_ref, self.t.f_ref)
        self.assertEqual(d, self.t)

    def test_inconsistent_fields_rejected(self):
        t = self.t
        bad = [
            dict(chi_ref=1.0, lambda_ref=999.0, eps_ref=1.0, f_ref=5.0),
            dict(chi_ref=t.chi_ref, lambda_ref=t.lambda_ref * 1.001, eps_ref=t.eps_ref, f_ref=t.f_ref),
            dict(chi_ref=t.chi_ref, lambda_ref=t.lambda_ref, eps_ref=t.eps_ref * 1.001, f_ref=t.f_ref),
            dict(chi_ref=t.chi_ref, lambda_ref=t.lambda_ref, eps_ref=t.eps_ref, f_ref=t.f_ref * 1.001),
            # hbar used instead of h for eps_ref: off by exactly 2*pi
            dict(chi_ref=t.chi_ref, lambda_ref=t.lambda_ref, eps_ref=t.eps_ref / (2 * math.pi), f_ref=t.f_ref),
            # angular frequency used instead of ordinary frequency
            # eps_ref computed as hbar*omega with omega = 2*pi*f stored in f_ref, chi = 1/omega
            dict(chi_ref=1.0 / t.omega_ref, lambda_ref=m.C_EXACT / t.omega_ref,
                 eps_ref=m.HBAR_EXACT * t.omega_ref, f_ref=t.f_ref),
        ]
        for kw in bad:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                m.ReferenceTriad(**kw)

    def test_small_rounding_perturbation_within_rtol_accepted(self):
        t = self.t
        m.ReferenceTriad(t.chi_ref, t.lambda_ref * (1 + 1e-13), t.eps_ref, t.f_ref)
        with self.assertRaises(ValueError):
            m.ReferenceTriad(t.chi_ref, t.lambda_ref * (1 + 1e-11), t.eps_ref, t.f_ref)

    def test_direct_invalid_values_rejected(self):
        t = self.t
        for bad in (0.0, -1.0, NAN, INF, -INF):
            for field in ("chi_ref", "lambda_ref", "eps_ref", "f_ref"):
                kw = dict(chi_ref=t.chi_ref, lambda_ref=t.lambda_ref, eps_ref=t.eps_ref, f_ref=t.f_ref)
                kw[field] = bad
                with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                    m.ReferenceTriad(**kw)
        with self.assertRaises(TypeError):
            m.ReferenceTriad("1", t.lambda_ref, t.eps_ref, t.f_ref)

    def test_frozen(self):
        with self.assertRaises(Exception):
            self.t.chi_ref = 1.0


class TriadIdentityTests(unittest.TestCase):
    def test_triad_relations_across_decades(self):
        for f in DECADES:
            with self.subTest(f=f):
                t = m.triad_from_frequency(f)
                self.assertLessEqual(abs(t.chi_ref * f - 1.0), 1e-15)
                self.assertLessEqual(abs(t.lambda_ref / (m.C_EXACT * t.chi_ref) - 1.0), 1e-15)
                self.assertLessEqual(abs(t.eps_ref / (m.H_EXACT * f) - 1.0), 1e-15)
                self.assertLessEqual(abs(t.lambda_ref * f / m.C_EXACT - 1.0), 1e-15)

    def test_chronon_roundtrip(self):
        for chi in (1e-30, 1e-15, 1.0, 1e6):
            with self.subTest(chi=chi):
                t = m.triad_from_chronon(chi)
                self.assertLessEqual(abs(t.chi_ref / chi - 1.0), 1e-15)

    def test_one_hertz_si_definitions(self):
        t = m.triad_from_frequency(1.0)
        self.assertEqual((t.chi_ref, t.lambda_ref, t.eps_ref), (1.0, 299792458.0, 6.62607015e-34))


class RoundTripTests(unittest.TestCase):
    """SI<->QESI round trips: unit conversion only, NOT accuracy gain."""

    def test_roundtrip_across_decades(self):
        worst = 0.0
        for f in DECADES:
            t = m.triad_from_frequency(f)
            for dim, scale in (("time", t.chi_ref), ("length", t.lambda_ref), ("energy", t.eps_ref)):
                for mult in (1e-9, 0.3, 1.0, 7.25, 1e9, -2.5):
                    x = mult * scale
                    q = m.si_to_qesi(x, t, dim)
                    back = m.qesi_to_si(q, t, dim)
                    rel = abs(back - x) / abs(x)
                    worst = max(worst, rel)
                    with self.subTest(f=f, dim=dim, mult=mult):
                        self.assertLessEqual(rel, 4e-16)
                    q2 = m.si_to_qesi(m.qesi_to_si(mult, t, dim), t, dim)
                    self.assertLessEqual(abs(q2 - mult) / abs(mult), 4e-16)
        self.assertLessEqual(worst, 4e-16)

    def test_reference_unit_maps_to_one(self):
        t = m.triad_from_frequency(9.192631770e9)  # Cs hyperfine frequency as an arbitrary declared f_ref
        self.assertEqual(m.si_to_qesi(t.chi_ref, t, "time"), 1.0)
        self.assertEqual(m.si_to_qesi(t.lambda_ref, t, "length"), 1.0)
        self.assertEqual(m.si_to_qesi(t.eps_ref, t, "energy"), 1.0)

    def test_zero_preserved_and_invalid_dimension(self):
        t = m.triad_from_frequency(1.0)
        self.assertEqual(m.si_to_qesi(0.0, t, "time"), 0.0)
        self.assertEqual(m.qesi_to_si(0, t, "energy"), 0.0)
        with self.assertRaises(ValueError):
            m.si_to_qesi(1.0, t, "mass")
        with self.assertRaises(TypeError):
            m.si_to_qesi(1.0, (1.0, 1.0, 1.0), "time")
        for v in (NAN, INF, True):
            with self.subTest(v=v), self.assertRaises((ValueError, TypeError)):
                m.qesi_to_si(v, t, "length")

    def test_conversion_overflow_rejected(self):
        t = m.triad_from_frequency(1.0)
        with self.assertRaises(ValueError):
            m.qesi_to_si(1e308, t, "length")


class PlanckTests(unittest.TestCase):
    def test_planck_values_against_published_codata(self):
        # CODATA 2018 published values: t_P = 5.391247(60)e-44 s, E_P = 1.956082(22)e9 J
        # (independent published reference values; tolerance = their quoted uncertainty).
        self.assertLessEqual(abs(m.planck_time() - 5.391247e-44) / 5.391247e-44, 60e-6 / 5.391247)
        self.assertLessEqual(abs(m.planck_energy() - 1.956082e9) / 1.956082e9, 0.000022e9 / 1.956082e9)

    def test_two_pi_relation(self):
        r = m.planck_two_pi_check()
        self.assertLessEqual(r["relative_deviation_from_two_pi"], 1e-15)
        self.assertLessEqual(r["relative_deviation_h_over_EP_vs_2pi_tP"], 1e-15)
        # negative control: naive equality h/t_P == E_P is false by factor 2*pi
        self.assertGreater(abs(r["ratio_h_over_tP_to_EP"] - 1.0), 5.0)
        # t_P * E_P == hbar * c^2 (identity)
        self.assertLessEqual(abs(r["t_P_s"] * r["E_P_J"] / m.HBAR_EXACT - 1.0), 1e-15)

    def test_uncertainty_propagation_from_G(self):
        r = m.planck_two_pi_check()
        self.assertAlmostEqual(r["t_P_relative_uncertainty_from_G"], 1.1e-5, delta=1e-18)
        # numerical derivative check: d ln t_P / d ln G = +1/2, d ln E_P / d ln G = -1/2
        d = 1e-6
        g0 = m.G_CODATA
        s_t = math.log(m.planck_time(g0 * (1 + d)) / m.planck_time(g0 * (1 - d))) / math.log((1 + d) / (1 - d))
        s_e = math.log(m.planck_energy(g0 * (1 + d)) / m.planck_energy(g0 * (1 - d))) / math.log((1 + d) / (1 - d))
        self.assertAlmostEqual(s_t, 0.5, delta=1e-8)
        self.assertAlmostEqual(s_e, -0.5, delta=1e-8)
        for bad in (0.0, -1.0, NAN, True):
            with self.subTest(bad=bad), self.assertRaises((ValueError, TypeError)):
                m.planck_time(bad)

    def test_historical_quantel_reconciliation(self):
        r = m.historical_quantel_reconciliation()
        # preserved recorded values
        self.assertEqual(r["recorded_h_claim_J"], 1.229e10)
        self.assertEqual(r["recorded_hbar_claim_J"], 1.956e9)
        self.assertEqual(r["chi_s"], 5.391e-44)
        # both recorded values agree with h/chi and hbar/chi respectively within 1e-4 relative
        self.assertLess(abs(r["relative_difference_h_claim"]), 1e-4)
        self.assertLess(abs(r["relative_difference_hbar_claim"]), 1e-4)
        self.assertAlmostEqual(r["relative_difference_h_claim"], 8.0167e-5, delta=1e-8)
        self.assertAlmostEqual(r["relative_difference_hbar_claim"], 8.7453e-5, delta=1e-8)
        # recorded values equal the computed ones within 4-significant-digit rounding of chi and claims
        budget_h = r["chi_rounding_half_width_relative"] + r["h_claim_rounding_half_width_relative"]
        budget_hb = r["chi_rounding_half_width_relative"] + r["hbar_claim_rounding_half_width_relative"]
        self.assertLessEqual(abs(r["relative_difference_h_claim"]), budget_h)
        self.assertLessEqual(abs(r["relative_difference_hbar_claim"]), budget_hb)
        # the two recorded values differ by ~2*pi, consistent with h vs hbar conventions (Q-006)
        self.assertAlmostEqual(r["ratio_h_claim_to_hbar_claim"] / (2 * math.pi), 1.0, delta=2e-4)
        # E_P equals hbar/t_P, not h/t_P
        self.assertLessEqual(abs(r["E_P_J"] / r["hbar_over_chi_J"] * (r["t_P_s"] / r["chi_s"]) - 1.0), 1e-15)


class RelativityTests(unittest.TestCase):
    C = 299792458.0

    def test_boost_composition_matches_rapidity(self):
        betas = [-0.9999, -0.9, -0.5, -0.1, 0.0, 0.1, 0.3, 0.6, 0.9, 0.999, 0.9999]
        for b1 in betas:
            for b2 in betas:
                with self.subTest(b1=b1, b2=b2):
                    v1, v2 = b1 * self.C, b2 * self.C
                    a = m.lorentz_boost_composition(v1, v2)
                    b = m.rapidity_composition(v1, v2)
                    self.assertLessEqual(abs(a - b) / self.C, 1e-12)
                    self.assertLess(abs(a), self.C)
                    self.assertEqual(a, m.lorentz_boost_composition(v2, v1))

    def test_boost_limits(self):
        self.assertEqual(m.lorentz_boost_composition(0.0, 0.3 * self.C), 0.3 * self.C)
        v = 0.8 * self.C
        self.assertAlmostEqual(m.lorentz_boost_composition(v, -v), 0.0, delta=1e-9)
        # Galilean limit: small velocities compose approximately additively
        a, b = 1.0, 2.0
        self.assertAlmostEqual(m.lorentz_boost_composition(a, b), a + b, delta=1e-15)

    def test_boost_invalid_inputs(self):
        for v in (self.C, -self.C, 1.1 * self.C, NAN, INF, -INF):
            with self.subTest(v=v), self.assertRaises(ValueError):
                m.lorentz_boost_composition(v, 0.0)
            with self.subTest(v=v, arg="v2"), self.assertRaises(ValueError):
                m.lorentz_boost_composition(0.0, v)
        for v in (True, "0.5", None, 1j):
            with self.subTest(v=v), self.assertRaises(TypeError):
                m.lorentz_boost_composition(v, 0.0)

    def test_proper_time_vs_coordinate_time(self):
        dt = 10.0
        self.assertEqual(m.proper_time_segment(dt, 0.0), dt)
        prev = dt
        for beta in (0.01, 0.1, 0.5, 0.9, 0.99):
            tau = m.proper_time_segment(dt, beta * self.C)
            with self.subTest(beta=beta):
                self.assertLess(tau, dt)          # strictly less for 0<|v|<c
                self.assertLess(tau, prev)        # decreases with speed
                self.assertAlmostEqual(tau / dt, math.sqrt(1 - beta * beta), delta=1e-15)
                self.assertEqual(tau, m.proper_time_segment(dt, -beta * self.C))
            prev = tau

    def test_proper_time_is_worldline_dependent(self):
        # Two worldlines between the same events (same frame, same coordinate interval T):
        # stay-at-rest vs out-and-back at 0.6c. Same endpoints in spacetime, different proper time.
        T = 100.0
        rest = [(T, 0.0)]
        travel = [(T / 2, 0.6 * self.C), (T / 2, -0.6 * self.C)]
        self.assertEqual(m.coordinate_time_worldline(rest), m.coordinate_time_worldline(travel))
        tau_rest = m.proper_time_worldline(rest)
        tau_travel = m.proper_time_worldline(travel)
        self.assertEqual(tau_rest, T)
        self.assertAlmostEqual(tau_travel, 0.8 * T, delta=1e-12)
        self.assertLess(tau_travel, tau_rest)
        # piecewise worldline proper time is additive and independent of frame label only through inputs

    def test_worldline_invalid_inputs(self):
        with self.assertRaises(ValueError):
            m.proper_time_worldline([])
        with self.assertRaises(ValueError):
            m.proper_time_segment(-1.0, 0.0)
        with self.assertRaises(ValueError):
            m.proper_time_worldline([(1.0, self.C)])
        with self.assertRaises(TypeError):
            m.proper_time_worldline([(1.0, True)])
        with self.assertRaises(TypeError):
            m.proper_time_worldline("abc")
        with self.assertRaises(TypeError):
            m.proper_time_worldline([(1.0,)])


class OptimizedModeTests(unittest.TestCase):
    """Validation must hold under python -O (no assert-based checks)."""

    def _run(self, code, optimize):
        cmd = [sys.executable] + (["-O"] if optimize else []) + ["-c", code]
        return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)

    def test_validation_identical_under_O(self):
        code = (
            "import sys; sys.path.insert(0, 'src'); import qesi_m0_independent as m\n"
            "bad = [(m.triad_from_frequency, (float('nan'),)), (m.triad_from_frequency, (True,)),\n"
            "       (m.triad_from_frequency, (-1.0,)), (m.ReferenceTriad, (1.0, 999.0, 1.0, 5.0)),\n"
            "       (m.lorentz_boost_composition, (m.C_EXACT, 0.0))]\n"
            "out=[]\n"
            "for fn, args in bad:\n"
            "    try:\n"
            "        fn(*args); out.append('ACCEPTED')\n"
            "    except Exception as e:\n"
            "        out.append(type(e).__name__)\n"
            "print(__debug__, out)\n"
        )
        normal = self._run(code, False)
        opt = self._run(code, True)
        self.assertEqual(normal.returncode, 0, normal.stderr)
        self.assertEqual(opt.returncode, 0, opt.stderr)
        self.assertTrue(normal.stdout.startswith("True ['ValueError', 'TypeError', 'ValueError', 'ValueError', 'ValueError']"), normal.stdout)
        self.assertTrue(opt.stdout.startswith("False ['ValueError', 'TypeError', 'ValueError', 'ValueError', 'ValueError']"), opt.stdout)

    def test_source_contains_no_assert_statements(self):
        import ast
        with open(os.path.join(ROOT, "src", "qesi_m0_independent.py"), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        self.assertEqual([n for n in ast.walk(tree) if isinstance(n, ast.Assert)], [])

    def test_injected_failure_propagates_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_injected_failure.py"), "w", encoding="utf-8") as fh:
                fh.write("import unittest\nclass T(unittest.TestCase):\n    def test_fail(self):\n        self.assertEqual(1, 2)\n")
            for opt in ([], ["-O"]):
                r = subprocess.run([sys.executable] + opt + ["-m", "unittest", "discover", "-s", d, "-p", "test_injected_failure.py"],
                                   capture_output=True, text=True)
                with self.subTest(opt=opt):
                    self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
