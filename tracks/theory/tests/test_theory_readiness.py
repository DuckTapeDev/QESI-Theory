"""Track B: executable evidence/readiness gates; NOT equations-of-motion tests."""
import unittest

REQUIRED_SOURCE_FIELDS = (
    "source_id", "source_page", "action", "field_definitions",
    "boundary_conditions", "units", "gauge_symmetries"
)
REQUIRED_LATTICE_FIELDS = (
    "equations", "time_step", "spatial_step", "boundary_conditions",
    "solver", "initial_conditions", "random_seed"
)

def missing_fields(record, required):
    return tuple(key for key in required if not record.get(key))

def theory_claim_ready(record):
    """A physical claim cannot be marked ready without provenance and falsification."""
    required = ("equations", "observable", "parameter_values", "null_model",
                "falsification_threshold", "held_out_data", "uncertainty")
    return not missing_fields(record, required)

class TheoryReadinessTests(unittest.TestCase):
    def test_unrecovered_action_is_blocked(self):
        self.assertIn("action", missing_fields({"source_id": "historical-summary"}, REQUIRED_SOURCE_FIELDS))

    def test_lattice_without_solver_is_not_replicable(self):
        example = {key: "documented" for key in REQUIRED_LATTICE_FIELDS if key != "solver"}
        self.assertIn("solver", missing_fields(example, REQUIRED_LATTICE_FIELDS))

    def test_unsupported_claim_is_rejected(self):
        self.assertFalse(theory_claim_ready({"equations": "unspecified"}))

    def test_complete_metadata_is_only_eligible_for_review(self):
        example = {key: "example" for key in (
            "equations", "observable", "parameter_values", "null_model",
            "falsification_threshold", "held_out_data", "uncertainty"
        )}
        self.assertTrue(theory_claim_ready(example))
        # Metadata completeness is not mathematical consistency or experimental validation.

if __name__ == "__main__":
    unittest.main()
