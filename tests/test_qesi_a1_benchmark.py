"""Track A A1 tests: operational measurement schema, conversions, covariance, clock
baseline, and the three-arm benchmark harness. Standard library unittest only.

These are software-contract and algebraic/numerical checks on SYNTHETIC data.
They are not physical validation and do not demonstrate any accuracy gain.
"""
import math
import os
import sys
import unittest
from dataclasses import FrozenInstanceError, replace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

import qesi_a1_schema as s  # noqa: E402
import qesi_three_arm_benchmark as b  # noqa: E402

C = 299792458.0
H = 6.62607015e-34


def prov(**kw):
    d = dict(instrument="clock-A", calibration="cal-2026-01", timestamp="2026-12-24T00:00:00Z")
    d.update(kw)
    return s.Provenance(**d)


def rec(**kw):
    d = dict(
        measurand="elapsed time", operational_definition="interval between two clock ticks",
        value=2.0, standard_uncertainty=0.01, dimension=s.Dimension.TIME, unit_system="SI",
        reference_frequency_hz=None, planck_convention=s.PlanckConvention.H_ORDINARY_FREQ,
        reference_frame=s.ReferenceFrame.GCRS, time_scale=s.TimeScale.TT,
        worldline_id="wl-earth-001", environment="earth", provenance=prov(),
    )
    d.update(kw)
    return s.MeasurementRecord(**d)


class EnumTests(unittest.TestCase):
    def test_vocabularies(self):
        self.assertEqual({d.name for d in s.Dimension}, {"TIME", "LENGTH", "ENERGY", "FREQUENCY", "DIMENSIONLESS"})
        self.assertEqual({t.name for t in s.TimeScale}, {"TT", "TCG", "TCB", "TAI", "UTC", "PROPER_TIME"})
        self.assertEqual({f.name for f in s.ReferenceFrame},
                         {"GCRS", "BCRS", "SELENOCENTRIC", "AREOCENTRIC", "LOCAL_INERTIAL"})
        self.assertEqual({p.name for p in s.PlanckConvention}, {"H_ORDINARY_FREQ", "HBAR_ANGULAR_FREQ"})

    def test_proper_vs_coordinate(self):
        self.assertTrue(s.TimeScale.PROPER_TIME.is_proper_time)
        for t in s.TimeScale:
            if t is not s.TimeScale.PROPER_TIME:
                self.assertFalse(t.is_proper_time)


class RecordValidationTests(unittest.TestCase):
    def test_valid_record_and_immutable(self):
        r = rec()
        with self.assertRaises(FrozenInstanceError):
            r.value = 3.0

    def test_bool_and_nonreal_rejected_typeerror(self):
        for bad in (True, False, "2.0", None, 1 + 0j):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    rec(value=bad)
                with self.assertRaises(TypeError):
                    rec(standard_uncertainty=bad)

    def test_nonfinite_value_rejected(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rec(value=bad)

    def test_uncertainty_must_be_positive_finite(self):
        for bad in (0.0, -1.0, math.nan, math.inf):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rec(standard_uncertainty=bad)

    def test_placeholder_strings_rejected(self):
        for bad in ("", "   ", "TBD", "unknown", "TODO", "N/A", "placeholder", "example"):
            for field in ("measurand", "operational_definition", "worldline_id", "environment"):
                with self.subTest(bad=bad, field=field), self.assertRaises(ValueError):
                    rec(**{field: bad})
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                prov(instrument=bad)

    def test_enums_required(self):
        with self.assertRaises(TypeError):
            rec(dimension="time")
        with self.assertRaises(TypeError):
            rec(reference_frame="GCRS")
        with self.assertRaises(TypeError):
            rec(time_scale="TT")
        with self.assertRaises(TypeError):
            rec(planck_convention=None)

    def test_unit_system_and_reference_frequency(self):
        with self.assertRaises(ValueError):
            rec(unit_system="SI-ish")
        with self.assertRaises(ValueError):
            rec(unit_system="QESI", reference_frequency_hz=None)
        with self.assertRaises(TypeError):
            rec(unit_system="QESI", reference_frequency_hz=True)
        for bad in (0.0, -1.0, math.nan, math.inf, 1e-320, 1e308 * 10):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rec(unit_system="QESI", reference_frequency_hz=bad)

    def test_provenance_type(self):
        with self.assertRaises(TypeError):
            rec(provenance={"instrument": "x"})
        with self.assertRaises(TypeError):
            rec(provenance=None)


class CoherenceTests(unittest.TestCase):
    def coh(self, **kw):
        d = dict(definition="normalized first-order field correlation", observation_window_s=1.0,
                 estimator="sample g1", value=0.8)
        d.update(kw)
        return s.CoherenceMetadata(**d)

    def test_valid(self):
        c = self.coh()
        self.assertFalse(c.coupling_authorized)
        r = rec(coherence=c)
        self.assertIs(r.coherence, c)

    def test_value_bounds(self):
        for bad in (-0.01, 1.01, math.nan, math.inf):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.coh(value=bad)
        with self.assertRaises(TypeError):
            self.coh(value=True)
        self.coh(value=0.0)
        self.coh(value=1.0)

    def test_coupling_refused(self):
        with self.assertRaises(ValueError):
            self.coh(coupling_authorized=True)
        with self.assertRaises(ValueError):
            self.coh().apply_to_value(1.0)

    def test_placeholders(self):
        with self.assertRaises(ValueError):
            self.coh(definition="TBD")
        with self.assertRaises(ValueError):
            self.coh(estimator="")


class TriadConversionTests(unittest.TestCase):
    def test_triad_definitions(self):
        t = s.triad_from_frequency(1.0)
        self.assertEqual((t.chi_ref_s, t.lambda_ref_m, t.eps_ref_j), (1.0, C, H))

    def test_scales(self):
        f = 5e14
        pc = s.PlanckConvention.H_ORDINARY_FREQ
        self.assertEqual(s.scale_for_dimension(s.Dimension.TIME, f, pc), 1 / f)
        self.assertAlmostEqual(s.scale_for_dimension(s.Dimension.LENGTH, f, pc) / (C / f), 1.0, places=15)
        self.assertAlmostEqual(s.scale_for_dimension(s.Dimension.ENERGY, f, pc) / (H * f), 1.0, places=15)
        self.assertEqual(s.scale_for_dimension(s.Dimension.FREQUENCY, f, pc), f)
        self.assertEqual(s.scale_for_dimension(s.Dimension.DIMENSIONLESS, f, pc), 1.0)

    def test_energy_scale_same_for_both_consistent_conventions(self):
        for f in (1.0, 9.192631770e9, 5e14, 1e-6, 1e30):
            a = s.scale_for_dimension(s.Dimension.ENERGY, f, s.PlanckConvention.H_ORDINARY_FREQ)
            bb = s.scale_for_dimension(s.Dimension.ENERGY, f, s.PlanckConvention.HBAR_ANGULAR_FREQ)
            with self.subTest(f=f):
                self.assertLessEqual(abs(a - bb) / a, 4e-16)

    def test_roundtrip_all_dimensions_and_metadata_preserved(self):
        worst = 0.0
        for dim in s.Dimension:
            for f_ref in (1e-3, 1.0, 9.192631770e9, 5e14, 1e20):
                for v in (1e-6, 1.0, 123.456, 6.02e23):
                    r = rec(dimension=dim, value=v, standard_uncertainty=v * 1e-9,
                            coherence=s.CoherenceMetadata("g1", 2.0, "sample", 0.5))
                    q = s.convert_record_to_qesi(r, f_ref)
                    back = s.convert_record_to_si(q)
                    self.assertEqual(q.unit_system, "QESI")
                    self.assertEqual(back.unit_system, "SI")
                    self.assertEqual(s.metadata_of(r), s.metadata_of(q))
                    self.assertEqual(s.metadata_of(r), s.metadata_of(back))
                    worst = max(worst, abs(back.value - v) / v,
                                abs(back.standard_uncertainty - r.standard_uncertainty) / r.standard_uncertainty)
        self.assertLessEqual(worst, 1e-15)
        print(f"\n[roundtrip] worst relative error = {worst!r}")

    def test_linear_uncertainty_scaling(self):
        r = rec(dimension=s.Dimension.LENGTH, value=10.0, standard_uncertainty=0.5)
        f = 2.5e9
        q = s.convert_record_to_qesi(r, f)
        scale = C / f
        self.assertAlmostEqual(q.value / (10.0 / scale), 1.0, places=15)
        self.assertAlmostEqual(q.standard_uncertainty / (0.5 / scale), 1.0, places=15)
        self.assertEqual(q.reference_frequency_hz, f)

    def test_conversion_direction_and_convention_guards(self):
        r = rec()
        q = s.convert_record_to_qesi(r, 1e6)
        with self.assertRaises(ValueError):
            s.convert_record_to_qesi(q, 1e6)
        with self.assertRaises(ValueError):
            s.convert_record_to_si(r)
        with self.assertRaises(ValueError):
            s.convert_record_to_qesi(r, 1e6, s.PlanckConvention.HBAR_ANGULAR_FREQ)
        with self.assertRaises(TypeError):
            s.convert_record_to_qesi(r, True)


class PhotonConventionTests(unittest.TestCase):
    def test_consistent_pairings_agree(self):
        f = 4.5e14
        e1 = s.photon_energy(f, s.FrequencyKind.ORDINARY, s.PlanckConvention.H_ORDINARY_FREQ)
        e2 = s.photon_energy(2 * math.pi * f, s.FrequencyKind.ANGULAR, s.PlanckConvention.HBAR_ANGULAR_FREQ)
        self.assertLessEqual(abs(e1 - e2) / e1, 4e-16)

    def test_mixed_pairings_rejected_and_two_pi(self):
        f = 1e9
        with self.assertRaises(ValueError):
            s.photon_energy(f, s.FrequencyKind.ANGULAR, s.PlanckConvention.H_ORDINARY_FREQ)
        # the supplied number is omega = 2*pi*f but h is applied to it
        wrong = s.photon_energy_as_declared(2 * math.pi * f, s.FrequencyKind.ANGULAR, s.PlanckConvention.H_ORDINARY_FREQ)
        right = s.photon_energy(f, s.FrequencyKind.ORDINARY, s.PlanckConvention.H_ORDINARY_FREQ)
        self.assertAlmostEqual(wrong / right, 2 * math.pi, places=12)
        # the supplied number is ordinary f but hbar is applied to it
        wrong2 = s.photon_energy_as_declared(f, s.FrequencyKind.ORDINARY, s.PlanckConvention.HBAR_ANGULAR_FREQ)
        self.assertAlmostEqual(right / wrong2, 2 * math.pi, places=12)


class CovarianceTests(unittest.TestCase):
    def test_psd_checks(self):
        self.assertTrue(s.is_positive_semidefinite([[1, 0], [0, 1]]))
        self.assertTrue(s.is_positive_semidefinite([[1, 1], [1, 1]]))      # singular PSD
        self.assertTrue(s.is_positive_semidefinite([[0, 0], [0, 0]]))
        self.assertTrue(s.is_positive_semidefinite([[2, -1, 0], [-1, 2, -1], [0, -1, 2]]))
        self.assertFalse(s.is_positive_semidefinite([[1, 2], [2, 1]]))
        self.assertFalse(s.is_positive_semidefinite([[1, 0.3], [0.1, 1]]))  # asymmetric
        self.assertFalse(s.is_positive_semidefinite([[-1, 0], [0, 1]]))
        self.assertFalse(s.is_positive_semidefinite([[1, 0, 0], [0, 0, 1], [0, 1, 0]]))

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            s.validate_covariance([[1, 2], [2, 1]])
        with self.assertRaises(ValueError):
            s.validate_covariance([[-1]])
        with self.assertRaises(ValueError):
            s.validate_covariance([[1, math.nan], [math.nan, 1]])
        with self.assertRaises(TypeError):
            s.validate_covariance([[True]])
        with self.assertRaises(ValueError):
            s.validate_covariance([[1, 0], [0]])

    def test_propagation_known_result(self):
        # y = x1 + x2 with correlated inputs: var = s1 + s2 + 2 cov
        cov = [[4.0, 1.0], [1.0, 9.0]]
        out = s.propagate_linear_covariance([1.0, 2.0], cov, [[1.0, 1.0]])
        self.assertAlmostEqual(out[0][0], 15.0, places=12)
        # ignoring correlation would give 13
        self.assertNotAlmostEqual(out[0][0], 13.0, places=6)

    def test_propagation_identity_and_scaling(self):
        cov = [[4.0, 1.0], [1.0, 9.0]]
        ident = s.propagate_linear_covariance([0.0, 0.0], cov, [[1, 0], [0, 1]])
        self.assertEqual(ident, ((4.0, 1.0), (1.0, 9.0)))
        k = 3.0
        scaled = s.propagate_linear_covariance([0.0, 0.0], cov, [[k, 0], [0, k]])
        self.assertEqual(scaled, ((4.0 * k * k, k * k), (k * k, 9.0 * k * k)))

    def test_propagation_independent_reference_monte_carlo_free(self):
        # rotation Jacobian preserves eigenvalues: trace and determinant invariant
        th = 0.7
        J = [[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]
        cov = [[2.0, 0.5], [0.5, 1.0]]
        out = s.propagate_linear_covariance([1.0, 1.0], cov, J)
        self.assertAlmostEqual(out[0][0] + out[1][1], 3.0, places=12)
        det_in = 2.0 * 1.0 - 0.25
        det_out = out[0][0] * out[1][1] - out[0][1] * out[1][0]
        self.assertAlmostEqual(det_out, det_in, places=12)
        self.assertTrue(s.is_positive_semidefinite(out))

    def test_propagation_shape_errors(self):
        with self.assertRaises(ValueError):
            s.propagate_linear_covariance([1.0], [[1.0, 0.0], [0.0, 1.0]], [[1.0]])
        with self.assertRaises(ValueError):
            s.propagate_linear_covariance([1.0, 2.0], [[1.0, 0.0], [0.0, 1.0]], [[1.0]])

    def test_uncertainty_from_covariance(self):
        self.assertEqual(s.uncertainty_from_covariance([[9.0]]), 3.0)


class ClockBaselineTests(unittest.TestCase):
    def test_environments_distinct(self):
        u = {k: v.surface_potential_magnitude for k, v in s.CLOCK_ENVIRONMENTS.items()}
        self.assertEqual(set(u), {"earth", "moon", "mars", "deep_space"})
        self.assertEqual(len(set(round(x, 3) for x in u.values())), 4)
        # Body-only monopole GM/R ordering (the solar term dominates the totals).
        body = {k: v.gm_m3_s2 / v.radius_m for k, v in s.CLOCK_ENVIRONMENTS.items()}
        self.assertGreater(body["earth"], body["mars"])
        self.assertGreater(body["mars"], body["moon"])

    def test_sign_higher_clock_faster(self):
        p = s.clock_fractional_rate_difference("earth", 1000.0, 0.0, 0.0, 1e9)
        self.assertGreater(p.fractional_rate_difference_si, 0.0)
        p2 = s.clock_fractional_rate_difference("earth", -1000.0, 0.0, 0.0, 1e9)
        self.assertLess(p2.fractional_rate_difference_si, 0.0)

    def test_independent_formula(self):
        env = s.CLOCK_ENVIRONMENTS["mars"]
        h, va, vb = 250.0, 300.0, 10.0
        du = env.gm_m3_s2 * h / (env.radius_m * (env.radius_m + h))
        expected = du / C ** 2 - (va * va - vb * vb) / (2 * C ** 2)
        p = s.clock_fractional_rate_difference("mars", h, va, vb, 9.192631770e9)
        self.assertEqual(p.fractional_rate_difference_si, expected)

    def test_gps_order_of_magnitude(self):
        # GPS satellite: r ~ 26560 km, v ~ 3874 m/s; net fractional rate ~ +4.46e-10.
        # Textbook sanity check only (order 1e-3 relative), not an ephemeris validation.
        R = 6.378137e6
        alt = 2.6560e7 - R
        grav = s.clock_fractional_rate_difference("earth", alt, 0.0, 0.0, 1.0).fractional_rate_difference_si
        v = 3874.0
        surf_rot = 465.1
        kin = -(v * v - surf_rot * surf_rot) / (2 * C * C)
        net = grav + kin
        self.assertAlmostEqual(net / 4.46e-10, 1.0, delta=5e-3)

    def test_si_qesi_identical_physics(self):
        worst = 0.0
        for env in s.CLOCK_ENVIRONMENTS:
            for f_ref in (1.0, 1e6, 5e14):
                a = s.clock_fractional_rate_difference(env, 1234.0, 250.0, 5.0, 9.192631770e9, "SI")
                c = s.clock_fractional_rate_difference(env, 1234.0, 250.0, 5.0, 9.192631770e9, "QESI", f_ref)
                self.assertEqual(a.fractional_rate_difference_si, c.fractional_rate_difference_si)
                back = c.rate_difference_native * c.native_unit_scale_hz
                worst = max(worst, abs(back - a.rate_difference_native) / abs(a.rate_difference_native))
        self.assertLessEqual(worst, 1e-15)
        print(f"\n[clock B vs C] worst relative difference = {worst!r}")

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            s.clock_fractional_rate_difference("jupiter", 1.0, 0.0, 0.0, 1.0)
        with self.assertRaises(TypeError):
            s.clock_fractional_rate_difference("earth", True, 0.0, 0.0, 1.0)
        with self.assertRaises(ValueError):
            s.clock_fractional_rate_difference("earth", 1.0, math.nan, 0.0, 1.0)
        with self.assertRaises(ValueError):
            s.clock_fractional_rate_difference("earth", 1.0, 0.0, 0.0, 1.0, "QESI", None)
        with self.assertRaises(ValueError):
            s.fractional_frequency_shift(1e20, 0.0)


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep = b.run_three_arm_benchmark(seed=20261224, n_trials=200)

    def test_deterministic(self):
        again = b.run_three_arm_benchmark(seed=20261224, n_trials=200)
        self.assertEqual(self.rep["trials"], again["trials"])
        other = b.run_three_arm_benchmark(seed=1, n_trials=200)
        self.assertNotEqual([r["error_class"] for r in self.rep["trials"]],
                            [r["error_class"] for r in other["trials"]])

    def test_class_allocation_and_environments(self):
        counts = {}
        envs = set()
        for r in self.rep["trials"]:
            counts[r["error_class"]] = counts.get(r["error_class"], 0) + 1
            if r["error_class"] == "clean":
                envs.add(r["environment"])
        self.assertEqual(sum(counts.values()), 200)
        self.assertTrue(all(v in (33, 34) for v in counts.values()))
        self.assertEqual(envs, {"earth", "moon", "mars", "deep_space"})

    def test_clean_controls_all_arms_agree(self):
        for r in self.rep["trials"]:
            if r["error_class"] != "clean":
                continue
            with self.subTest(trial=r["trial_id"]):
                self.assertFalse(r["flag_A"] or r["flag_B"] or r["flag_C"])
                a, bb, c = r["cand_rate_si_A"], r["cand_rate_si_B"], r["cand_rate_si_C"]
                self.assertLessEqual(abs(a - bb) / abs(bb), 1e-12)
                self.assertLessEqual(abs(bb - c) / abs(bb), 1e-12)

    def test_b_and_c_tie_null_result(self):
        self.assertEqual(self.rep["flag_disagreements_B_vs_C"], 0)
        self.assertEqual(self.rep["arms"]["B"], self.rep["arms"]["C"])
        self.assertLessEqual(self.rep["agreement_B_vs_C"]["max_rel_diff_candidate"], 1e-12)
        self.assertTrue(self.rep["null_B_vs_C"])

    def test_metadata_arms_detect_injected_errors(self):
        for arm in ("B", "C"):
            for cls in b.CLASSES[1:]:
                with self.subTest(arm=arm, cls=cls):
                    self.assertEqual(self.rep["arms"][arm]["by_class"][cls]["rate"], 1.0)
            self.assertEqual(self.rep["arms"][arm]["false_positive_rate"], 0.0)

    def test_arm_a_blind_to_metadata_errors(self):
        for cls in ("frame_mismatch", "time_scale_mismatch", "convention_mismatch", "provenance_or_covariance"):
            with self.subTest(cls=cls):
                self.assertEqual(self.rep["arms"]["A"]["by_class"][cls]["rate"], 0.0)
        # Arm A catches NaN/inf but not bool or negative frequency
        for r in self.rep["trials"]:
            if r["error_class"] == "numeric_corruption":
                mode = r["subtype"].split("=")[-1]
                self.assertEqual(r["flag_A"], mode in ("nan", "inf"), r)

    def test_arms_do_not_receive_labels(self):
        trials, labels = b.generate_trials()
        self.assertFalse(hasattr(trials[0], "error_class"))
        self.assertEqual(len(labels), 200)

    def test_argument_validation(self):
        with self.assertRaises(TypeError):
            b.generate_trials(seed=True)
        with self.assertRaises(ValueError):
            b.generate_trials(n_trials=3)

    def test_summary_text(self):
        txt = b.summary_text(self.rep)
        self.assertIn("NULL B-vs-C result: True", txt)


if __name__ == "__main__":
    unittest.main()
