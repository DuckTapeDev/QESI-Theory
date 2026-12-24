"""Track B B0 readiness-gate tests (strictly separate from Track A).

Metadata completeness/validity checks only. Nothing here is replication, mathematical
consistency, or physical validation of the historical 22-field theory.
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

import qesi_b0_readiness_audit as b0  # noqa: E402


def lattice(**kw):
    d = dict(equations="declared reconstruction equations (labelled)", time_step=0.01,
             spatial_step=1.0, boundary_conditions="periodic", solver="declared RK4",
             initial_conditions="declared Gaussian packet", random_seed=0,
             grid_size=(64, 64), raw_outputs="artifacts/recon_run_0001.json",
             provenance_mode="reconstruction")
    d.update(kw)
    return d


class SeedTests(unittest.TestCase):
    def test_seed_zero_accepted(self):
        rep = b0.audit_lattice_record(lattice(random_seed=0))
        self.assertTrue(rep.ok, rep.problems)

    def test_invalid_seeds(self):
        for bad in (True, False, None, 1.0, "0", -1):
            with self.subTest(bad=bad):
                self.assertIn("random_seed", b0.audit_lattice_record(lattice(random_seed=bad)).problems)
        d = lattice()
        del d["random_seed"]
        self.assertIn("random_seed", b0.audit_lattice_record(d).problems)


class PlaceholderTests(unittest.TestCase):
    def test_placeholders_rejected(self):
        for bad in ("", "   ", "TBD", "todo", "Unknown", "placeholder", "N/A", "example", "documented"):
            for key in ("equations", "solver", "raw_outputs", "boundary_conditions", "initial_conditions"):
                with self.subTest(bad=bad, key=key):
                    self.assertIn(key, b0.audit_lattice_record(lattice(**{key: bad})).problems)

    def test_claim_placeholders_rejected_including_pr10_example(self):
        example = {k: "example" for k in b0.REQUIRED_CLAIM_FIELDS}
        self.assertFalse(b0.audit_claim_record(example).ok)
        good = {k: f"declared {k} reference" for k in b0.REQUIRED_CLAIM_FIELDS}
        self.assertTrue(b0.audit_claim_record(good).ok)

    def test_source_record(self):
        self.assertIn("action", b0.audit_source_record({"source_id": "historical-summary"}).problems)
        full = {k: f"recovered {k}" for k in b0.REQUIRED_SOURCE_FIELDS}
        self.assertTrue(b0.audit_source_record(full).ok)


class StepTests(unittest.TestCase):
    def test_time_step(self):
        for bad in (-1, 0, 0.0, math.nan, math.inf, -math.inf, True, "0.1", None):
            with self.subTest(bad=bad):
                self.assertIn("time_step", b0.audit_lattice_record(lattice(time_step=bad)).problems)
        self.assertTrue(b0.audit_lattice_record(lattice(time_step=1e-6)).ok)

    def test_spatial_step(self):
        for bad in (-1, 0, math.nan, True):
            with self.subTest(bad=bad):
                self.assertIn("spatial_step", b0.audit_lattice_record(lattice(spatial_step=bad)).problems)


class GridAndOutputTests(unittest.TestCase):
    def test_grid_required_and_valid(self):
        d = lattice()
        del d["grid_size"]
        self.assertIn("grid_size", b0.audit_lattice_record(d).problems)
        for bad in ((0, 32), (-32, 32), (32.0, 32), (True, 32), "64x64", (), 64):
            with self.subTest(bad=bad):
                self.assertIn("grid_size", b0.audit_lattice_record(lattice(grid_size=bad)).problems)

    def test_raw_outputs_required(self):
        d = lattice()
        del d["raw_outputs"]
        self.assertIn("raw_outputs", b0.audit_lattice_record(d).problems)

    def test_convergence_coverage(self):
        self.assertTrue(b0.convergence_grid_coverage([(32, 32), (64, 64), (128, 128), (256, 256)])["complete"])
        cov = b0.convergence_grid_coverage([(64, 64)])
        self.assertFalse(cov["complete"])
        self.assertEqual(cov["missing"], [(32, 32), (128, 128)])
        with self.assertRaises(ValueError):
            b0.convergence_grid_coverage([(True, 2)])


class ReplicationGateTests(unittest.TestCase):
    def test_reconstruction_labelled(self):
        res = b0.classify_lattice_claim(lattice(), "reconstruction")
        self.assertEqual(res["status"], "reconstruction")

    def test_replication_refused_when_originals_unavailable(self):
        res = b0.classify_lattice_claim(lattice(provenance_mode="recovered_original"), "replication")
        self.assertEqual(res["status"], "blocked")
        self.assertTrue(any("Q-005" in r for r in res["reasons"]))

    def test_replication_refused_for_reconstruction_mode(self):
        res = b0.classify_lattice_claim(lattice(), "replication", originals_available=True)
        self.assertEqual(res["status"], "blocked")

    def test_replication_eligible_only_with_originals_and_mode(self):
        res = b0.classify_lattice_claim(lattice(provenance_mode="recovered_original"), "replication",
                                        originals_available=True)
        self.assertEqual(res["status"], "replication_eligible_for_review")

    def test_false_recovered_label_blocked(self):
        res = b0.classify_lattice_claim(lattice(provenance_mode="recovered_original"), "reconstruction")
        self.assertEqual(res["status"], "blocked")

    def test_invalid_mode_and_claim(self):
        self.assertIn("provenance_mode", b0.audit_lattice_record(lattice(provenance_mode="original")).problems)
        with self.assertRaises(ValueError):
            b0.classify_lattice_claim(lattice(), "proof")
        with self.assertRaises(TypeError):
            b0.classify_lattice_claim(lattice(), "replication", originals_available=1)

    def test_seed_zero_reconstruction_not_blocked_by_seed(self):
        res = b0.classify_lattice_claim(lattice(random_seed=0), "reconstruction")
        self.assertEqual(res["status"], "reconstruction")


if __name__ == "__main__":
    unittest.main()
