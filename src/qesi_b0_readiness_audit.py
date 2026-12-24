#!/usr/bin/env python3
"""Track B — B0 readiness-gate hardening (source recovery & claim readiness).

Author: GrokBot (Nyx). Standard library only. STRICTLY SEPARATE from Track A.

Track B is an unvalidated hypothesis archive (Q-002). This module checks METADATA
COMPLETENESS AND VALIDITY of source-recovery / lattice-replication / claim records.
Metadata completeness is NEVER mathematical consistency, replication, or physical
validation.

Hardening relative to PR #10 tracks/theory/tests/test_theory_readiness.py:
* random_seed = 0 is a VALID integer seed (PR #10 treated falsy 0 as missing).
  bool, None, floats and strings are rejected as seeds.
* Placeholder strings ("", whitespace, "TBD", "TODO", "unknown", "placeholder",
  "N/A", "example", ...) are rejected.
* time_step and spatial_step must be finite real numbers strictly > 0
  (rejects -1, 0, NaN, +/-inf, bool).
* Lattice records must declare grid_size (tuple of positive ints) and a raw_outputs
  artifact reference.
* provenance_mode distinguishes "recovered_original" from "reconstruction". A
  "replication" claim is refused unless provenance_mode == "recovered_original" AND
  the original v1.2 equations, timestep, boundaries, solver, initial conditions,
  seeds and raw outputs are present and valid. Originals are private/unrecovered
  under Q-005, so no current record can be certified as a replication.

Exception contract: validators return structured reports; they do not rely on assert,
so behaviour is identical under python -O.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

PLACEHOLDERS = frozenset({
    "", "tbd", "todo", "unknown", "placeholder", "n/a", "na", "none", "null",
    "example", "documented", "?", "-", "xxx", "unspecified", "missing",
})

REQUIRED_SOURCE_FIELDS: Tuple[str, ...] = (
    "source_id", "source_page", "action", "field_definitions",
    "boundary_conditions", "units", "gauge_symmetries",
)
REQUIRED_LATTICE_FIELDS: Tuple[str, ...] = (
    "equations", "time_step", "spatial_step", "boundary_conditions", "solver",
    "initial_conditions", "random_seed", "grid_size", "raw_outputs", "provenance_mode",
)
REQUIRED_CLAIM_FIELDS: Tuple[str, ...] = (
    "equations", "observable", "parameter_values", "null_model",
    "falsification_threshold", "held_out_data", "uncertainty",
)
PROVENANCE_MODES = ("recovered_original", "reconstruction")
V13_CONVERGENCE_GRIDS: Tuple[Tuple[int, int], ...] = ((32, 32), (64, 64), (128, 128))


@dataclass
class AuditReport:
    kind: str
    problems: Dict[str, str] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems

    def add(self, key: str, msg: str) -> None:
        self.problems[key] = msg


def _is_placeholder(v: object) -> bool:
    return isinstance(v, str) and v.strip().lower() in PLACEHOLDERS


def check_text(report: AuditReport, record: dict, key: str) -> None:
    if key not in record or record[key] is None:
        report.add(key, "missing")
        return
    v = record[key]
    if not isinstance(v, str):
        report.add(key, f"must be a descriptive string, got {type(v).__name__}")
    elif _is_placeholder(v):
        report.add(key, f"placeholder value {v!r}")


def check_positive_real(report: AuditReport, record: dict, key: str) -> None:
    if key not in record or record[key] is None:
        report.add(key, "missing")
        return
    v = record[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        report.add(key, f"must be a real number (bool excluded), got {type(v).__name__}")
        return
    try:
        x = float(v)
    except OverflowError:
        report.add(key, "too large for float")
        return
    if not math.isfinite(x):
        report.add(key, f"must be finite, got {x!r}")
    elif x <= 0.0:
        report.add(key, f"must be > 0, got {x!r}")


def check_seed(report: AuditReport, record: dict, key: str = "random_seed") -> None:
    if key not in record or record[key] is None:
        report.add(key, "missing")
        return
    v = record[key]
    if isinstance(v, bool) or not isinstance(v, int):
        report.add(key, f"seed must be an int (bool excluded), got {type(v).__name__}")
    elif v < 0:
        report.add(key, f"seed must be >= 0, got {v}")
    # v == 0 is valid.


def check_grid_size(report: AuditReport, record: dict, key: str = "grid_size") -> None:
    if key not in record or record[key] is None:
        report.add(key, "missing")
        return
    v = record[key]
    if isinstance(v, (str, bytes)) or not isinstance(v, (tuple, list)):
        report.add(key, f"grid_size must be a tuple/list of positive ints, got {type(v).__name__}")
        return
    if len(v) < 1:
        report.add(key, "grid_size is empty")
        return
    for i, n in enumerate(v):
        if isinstance(n, bool) or not isinstance(n, int):
            report.add(key, f"grid_size[{i}] must be an int (bool excluded), got {type(n).__name__}")
            return
        if n <= 0:
            report.add(key, f"grid_size[{i}] must be > 0, got {n}")
            return


def audit_source_record(record: dict) -> AuditReport:
    rep = AuditReport("source")
    if not isinstance(record, dict):
        rep.add("record", "must be a dict")
        return rep
    for k in REQUIRED_SOURCE_FIELDS:
        check_text(rep, record, k)
    return rep


def audit_lattice_record(record: dict) -> AuditReport:
    """Validity of a lattice run record. Does NOT certify replication (see classify_lattice_claim)."""
    rep = AuditReport("lattice")
    if not isinstance(record, dict):
        rep.add("record", "must be a dict")
        return rep
    for k in ("equations", "boundary_conditions", "solver", "initial_conditions", "raw_outputs"):
        check_text(rep, record, k)
    for k in ("time_step", "spatial_step"):
        check_positive_real(rep, record, k)
    check_seed(rep, record)
    check_grid_size(rep, record)
    mode = record.get("provenance_mode")
    if mode is None:
        rep.add("provenance_mode", "missing")
    elif mode not in PROVENANCE_MODES:
        rep.add("provenance_mode", f"must be one of {PROVENANCE_MODES}, got {mode!r}")
    return rep


def classify_lattice_claim(record: dict, claimed: str,
                           originals_available: bool = False) -> dict:
    """Classify a lattice claim as one of:
       'replication_eligible_for_review', 'reconstruction', 'blocked'.

    claimed: 'replication' or 'reconstruction'.
    originals_available: whether the author has released the frozen v1.2 originals
    (Q-005). Defaults to False, matching the current public repository state."""
    if claimed not in ("replication", "reconstruction"):
        raise ValueError("claimed must be 'replication' or 'reconstruction'")
    if not isinstance(originals_available, bool):
        raise TypeError("originals_available must be a bool")
    rep = audit_lattice_record(record)
    mode = record.get("provenance_mode") if isinstance(record, dict) else None
    reasons = [f"{k}: {v}" for k, v in rep.problems.items()]
    if claimed == "replication":
        if mode != "recovered_original":
            reasons.append("replication requires provenance_mode == 'recovered_original'")
        if not originals_available:
            reasons.append("original v1.2 equations/seeds/outputs are not recovered (Q-005); "
                           "replication cannot be certified")
        status = "blocked" if reasons else "replication_eligible_for_review"
    else:
        if mode == "recovered_original" and not originals_available:
            reasons.append("provenance_mode 'recovered_original' asserted but originals are unavailable (Q-005)")
        status = "blocked" if reasons else "reconstruction"
    return {"status": status, "claimed": claimed, "reasons": reasons,
            "note": "Eligibility for review is not replication, consistency, or validation."}


def convergence_grid_coverage(grids: Sequence[Sequence[int]]) -> dict:
    """Report which v1.3 convergence grids (32^2, 64^2, 128^2) are covered."""
    if isinstance(grids, (str, bytes)) or not isinstance(grids, Sequence):
        raise TypeError("grids must be a sequence of grid sizes")
    norm = []
    for g in grids:
        rep = AuditReport("grid")
        check_grid_size(rep, {"grid_size": g})
        if not rep.ok:
            raise ValueError(rep.problems["grid_size"])
        norm.append(tuple(g))
    present = [g for g in V13_CONVERGENCE_GRIDS if g in norm]
    missing = [g for g in V13_CONVERGENCE_GRIDS if g not in norm]
    return {"present": present, "missing": missing, "complete": not missing}


def audit_claim_record(record: dict) -> AuditReport:
    rep = AuditReport("claim")
    if not isinstance(record, dict):
        rep.add("record", "must be a dict")
        return rep
    for k in REQUIRED_CLAIM_FIELDS:
        check_text(rep, record, k)
    rep.notes.append("Metadata completeness is only eligibility for review, not validation.")
    return rep
