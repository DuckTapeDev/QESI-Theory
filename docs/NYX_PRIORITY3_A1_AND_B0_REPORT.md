# Nyx Priority 3 — Track A Milestone A1 (schema, covariance, three-arm benchmark) and Track B B0 readiness-gate hardening

**Author:** GrokBot (Nyx), Computational Research Lead. **Date:** 2026-12-24.
**Branch:** `nyx/track-a-a1-measurement-benchmark`, branched from `main` @ `e76e765`.
**Status:** submitted for independent review. Do not merge without Nicholas's authorization.
**Scope:** Track A (measurement science) and Track B (physical theory) are kept in separate modules, tests and claim statements. Nothing here validates QESI physically.

## 1. Files
| Path | Track | Purpose |
|---|---|---|
| `src/qesi_a1_schema.py` | A | Operational measurement contract (typed, immutable records), SI<->QESI conversion, linear covariance propagation with PSD checks, weak-field clock baseline |
| `src/qesi_three_arm_benchmark.py` | A | Preregistered, seeded, blinded-payload three-arm A/B/C benchmark harness |
| `tests/test_qesi_a1_benchmark.py` | A | 44 contract/algebraic/benchmark tests |
| `src/qesi_b0_readiness_audit.py` | B | Hardened B0 source-recovery / lattice / claim readiness gates |
| `tests/test_qesi_b0_readiness_audit.py` | B | 17 readiness-gate tests |
| `docs/NYX_PRIORITY3_A1_AND_B0_REPORT.md` | both (reported separately) | this record |

Paths were chosen to avoid collisions with PR #10 (`tracks/measurement/`, `tracks/theory/`) and PR #11 (`src/qesi_m0_independent.py`, `tests/test_qesi_m0_independent.py`). No CI workflow file is added because the local push token lacks the `workflow` scope. All code is Python standard library only.

## 2. Track A — A1 operational measurement contract

### 2.1 Design
* Frozen dataclasses: `Provenance`, `CoherenceMetadata`, `MeasurementRecord`, `QESIReferenceTriad`.
* Controlled vocabularies: `Dimension` {TIME, LENGTH, ENERGY, FREQUENCY, DIMENSIONLESS}; `TimeScale` {TT, TCG, TCB, TAI, UTC, PROPER_TIME} with `is_proper_time`; `ReferenceFrame` {GCRS, BCRS, SELENOCENTRIC, AREOCENTRIC, LOCAL_INERTIAL}; `PlanckConvention` {H_ORDINARY_FREQ (eps = h·f), HBAR_ANGULAR_FREQ (eps = hbar·omega)}; `FrequencyKind` {ORDINARY, ANGULAR}.
* Validation does not use `assert`. `TypeError` is raised for `bool` or non-real numbers and for non-enum values. `ValueError` is raised for NaN, ±inf, non-positive uncertainty, negative variance, non-symmetric or non-PSD covariance, placeholder strings ("", whitespace, TBD, TODO, unknown, N/A, placeholder, example, ...), QESI records without `reference_frequency_hz`, reference frequencies outside the normal float range, and under/overflow of converted values.
* `CoherenceMetadata` is metadata only. `coupling_authorized=True` is refused, and `apply_to_value` always refuses (Q-007 not approved).
* Q-006 stays open. Every record must declare a `PlanckConvention`, and conversion refuses to switch conventions silently. When consistently paired, h·f_ref and hbar·2π·f_ref give the same eps_ref (tested to ≤ 4e-16 relative). The convention label therefore does not change the numerical conversion; it matters for detecting h/f vs hbar/omega mis-pairings.
* Conversion: `value_qesi = value_si / scale`, `sigma_qesi = sigma_si / scale`, where scale is the SI size of one reference unit for the record's dimension. All metadata is preserved (tested field by field).

### 2.2 Covariance
`propagate_linear_covariance(values, covariance, jacobian)` returns J·Σ·Jᵀ. It checks that Σ is square and symmetric, has no negative diagonal entries, and is positive semidefinite. The PSD test is a pure-Python Cholesky factorization with diagonal pivoting, which accepts singular PSD matrices. Known-answer checks: correlated sum variance = 4 + 9 + 2·1 = 15; identity Jacobian; scaling by k gives k²; an orthogonal rotation preserves trace and determinant.

### 2.3 Clock baseline
Weak-field GR plus kinematic SR: Δf/f = ΔΦ/c² − Δv²/(2c²), with Φ = −GM/r. For clock A at radius R + h relative to clock B at R, ΔΦ = +GM·h/(R(R+h)). Illustrative spherical-monopole environments are provided for Earth, Moon, Mars and deep space. They are scenario parameters, not ephemerides, and they are not an A2 validation. The SI and QESI paths evaluate the same physics. QESI only re-expresses the dimensionful rate difference in units of f_ref. GPS-style sanity check: net fractional rate 4.4608e-10 against the textbook ≈ +4.46e-10 (order-of-magnitude check only).

**Defect found and fixed during development:** the first implementation used ΔU = −GM·h/(R(R+h)), which gave the wrong sign (a higher clock came out slower, −1.09e-13 for +1000 m on Earth). The sign test caught it and the sign was corrected before the scored run. Because all arms shared the helper, the bug did not affect B-vs-C agreement, which shows that cross-arm agreement cannot detect a shared physics error.

## 3. Track A — three-arm benchmark (pilot)

### 3.1 Preregistered design (in code)
* Arms: **A** SI-basic (bare numbers and unit labels; flags only missing or non-finite numerics and unit-label differences; `bool` passes as 1.0). **B** SI + `MeasurementRecord` validation (schema, frame, time scale, convention/frequency-kind pairing, provenance, covariance PSD, context checks). **C** the same records converted to QESI units (f_ref = 5e14 Hz), with exactly the same validation, converted back to SI.
* Seed 20261224, n_trials 200. Six classes with equal allocation: clean 34; frame mismatch 34; time-scale mismatch 33; convention mismatch 33; provenance/covariance 33; numeric corruption 33 (= 166 corrupted). Environments: earth 46, moon 50, mars 57, deep_space 47.
* Convention mismatch injects a metadata mis-pairing together with the corresponding 2π (or 1/2π) factor on the stored clock frequency.
* Each trial compares a correct reference record with a candidate record. Arms receive unlabelled payloads.
* Agreement tolerance: 1e-12 relative.
* Null rule: B and C are a null result if their flags are identical on every trial and their outputs agree within tolerance.

### 3.2 Results (`python src/qesi_three_arm_benchmark.py`, identical on Python 3.11.18, 3.12.16 and 3.13.5, normal and `-O`)
| Arm | Overall detection (corrupted) | False positives (clean) | clean | frame | time scale | convention | provenance/cov | numeric |
|---|---|---|---|---|---|---|---|---|
| A SI-basic | 12/166 = 0.0723 | 0/34 = 0.0000 | 0 | 0 | 0 | 0 | 0 | 12/33 = 0.3636 |
| B SI+metadata | 166/166 = 1.0000 | 0/34 = 0.0000 | 0 | 1 | 1 | 1 | 1 | 1 |
| C QESI+metadata | 166/166 = 1.0000 | 0/34 = 0.0000 | 0 | 1 | 1 | 1 | 1 | 1 |

* Arm A numeric detections: NaN 7/7 and inf 5/5 were caught; `bool` 0/8 and negative frequency 0/13 were missed.
* **B vs C:** 0 flag disagreements over 200 trials. On the 34 trials accepted by both, max relative difference |B − C| = 2.3021275463092245e-16 (3.11/3.12/3.13). On 3.13 an earlier intermediate build gave 2.11e-16 before the sign fix. **NULL B-vs-C result: True.**
* **A vs B on clean controls:** max relative difference 0.0 (all three arms agree exactly on clean trials).
* Seed robustness (not preregistered; sensitivity only): seeds 1, 2, 3, 42 and 777 give B = C = 1.0 detection, 0 false positives, null = True, and max |B − C| ≤ 2.28e-16. Arm A detection ranges from 0.0663 to 0.1205.

### 3.3 Honest interpretation
1. **Metadata effect (A vs B):** large on these injections. Schema and metadata validation caught every injected frame, time-scale, convention, provenance, covariance and numeric error, while bare SI caught only NaN/inf. **N, descriptive**, on synthetic data.
2. **Triad effect (B vs C):** **null.** Arm C matched Arm B exactly in detection, false positives and numerical output (within ~2e-16). This is expected: C applies the same validation to metadata that conversion preserves, and a unit conversion cannot add information. **N, descriptive.** It is not evidence against QESI as a representation, and it is not evidence of any QESI advantage.
3. **Caveats that limit how much the result means:**
   * B and C share one validation code path (`_validated_arm`). Identical flags are therefore partly guaranteed by construction. The substantive check is that the QESI conversion preserves metadata and values to rounding.
   * Every injected error was visible in fields that B/C validate. There were no silent numeric corruptions that leave metadata self-consistent (for example, a wrong GM for the body, or a 2π error with consistent labels). Detection rates of 1.0 would not carry over to such errors.
   * The injector and the arms were written by the same agent, so blinding is procedural only. This is a pilot, not the independent held-out evaluation in the PR #7 protocol.
   * Developer effort, runtime and uncertainty coverage were not measured.
   * No experimental data were used. Zero **E** claims.

## 4. Track B — B0 readiness-gate hardening (separate claims)
Fixes for the defects reproduced in PR #10 `tracks/theory/tests/test_theory_readiness.py`:
| PR #10 defect | Hardened behaviour | Test |
|---|---|---|
| `random_seed = 0` treated as missing (falsy) | 0 accepted; `bool`, None, float, str, negative rejected | SeedTests |
| placeholders ("TBD", "example", ...) accepted | "", whitespace, TBD, TODO, unknown, placeholder, N/A, example, documented rejected | PlaceholderTests |
| `time_step = -1` accepted | time_step and spatial_step must be finite and > 0 | StepTests |
| `grid_size` and `raw_outputs` absent | both required; grid_size is a tuple of positive ints (bool excluded); v1.3 32²/64²/128² coverage report | GridAndOutputTests |
| replication vs reconstruction not distinguished | `provenance_mode` ∈ {recovered_original, reconstruction}; "replication" is blocked unless the mode is recovered_original AND originals are available (default False, Q-005) | ReplicationGateTests |

A complete record is only *eligible for review*. It is never replication, consistency or validation. The original v1.2 lattice specification remains unrecovered (Priority 1 inventory), so no record can currently be classified as a replication.

## 5. Tests run (actual)
| Command | 3.11.18 | 3.12.16 | 3.13.5 |
|---|---|---|---|
| `python -m unittest discover -s tests -p test_qesi_a1_benchmark.py -v` | PASSED 44/44 | PASSED 44/44 | PASSED 44/44 |
| `python -O -m unittest discover -s tests -p test_qesi_a1_benchmark.py -v` | PASSED 44/44 | PASSED 44/44 | PASSED 44/44 |
| `python -m unittest discover -s tests -p test_qesi_b0_readiness_audit.py -v` | PASSED 17/17 | PASSED 17/17 | PASSED 17/17 |
| `python -O -m unittest discover -s tests -p test_qesi_b0_readiness_audit.py -v` | PASSED 17/17 | PASSED 17/17 | PASSED 17/17 |
| Injected failure (copy of suite + 1 deliberate failing test), normal and `-O`, both suites | FAILED, exit 1 (45 / 18 ran) | FAILED, exit 1 | FAILED, exit 1 |

GitHub Actions CI: NOT RUN (no workflow added).

Development failures, preserved: the first A1 run had 6 failures. One was a real implementation defect (clock sign, §2.3). Two were exact-equality tests defeated by rounding (C·(1/f) vs C/f). One was a wrong test input for the 2π check. Two were wrong test expectations (Mars vs Moon total potential is dominated by the solar term; GPS sign followed from the clock sign bug). Separately, an early benchmark build let Arm A reinterpret angular-labelled clean frequencies, so clean A-vs-B differed by 0.8408 relative. Arm A was changed to use the stored Hz value directly. That change was made after observing outputs, before the scored run, and it is disclosed here.

## 6. v1.3 mandatory result record (Track A benchmark)
* **Measurand:** fractional clock-rate difference between two clock worldlines; error-detection flags per arm.
* **Operational definition:** Δf/f computed from the weak-field formula; a trial is "detected" if the arm flags it under its preregistered rules.
* **Reference/calibration:** SI exact c, h; synthetic clocks at 9.192631770e9, 4.2922800422987e14 or 1e6 Hz; QESI f_ref = 5e14 Hz.
* **Environment/boundaries:** synthetic Earth, Moon, Mars and deep-space monopole scenarios; weak-field validity |ΔU|/c² ≤ 1e-3.
* **Resolution/window:** not applicable (algebraic evaluation, no time series).
* **Model:** weak-field GR + SR; no QESI correction.
* **Identifiable equivalence class:** SI and QESI records are unit-equivalent representations of the same measurement; they cannot be distinguished by physical output.
* **Coherence signature:** not used in scoring; coherence is metadata only.
* **Invariance audit:** SI↔QESI↔SI round trip ≤ 1.16e-16 relative over 5 dimensions and f_ref 1e-3 to 1e20; B vs C ≤ 2.31e-16; results identical across 3 Python versions and `-O`.
* **Uncertainty ledger:** record-level standard uncertainty with linear scaling; covariance propagation tested; model error and ephemeris uncertainty not included.
* **Null/alternative models:** clean negative controls; Arm B is the null for the triad effect.
* **Calibration data:** none (synthetic). **Held-out validation:** none; the seed-robustness runs are sensitivity checks only.
* **Known failures:** see §3.3 caveats and §5 development failures.
* **Evidence/interpretation:** see §7.
* **Reproducibility:** seed 20261224, commands above, standard library only.

## 7. Evidence classification
| Claim | Label |
|---|---|
| SI↔QESI conversion is a linear unit change preserving metadata and scaling uncertainty linearly | D, descriptive |
| Consistent h·f and hbar·omega pairings agree; mixed pairings differ by 2π | D, descriptive |
| Linear covariance propagation JΣJᵀ with PSD validation | D, descriptive (implementation N) |
| Weak-field clock formula sign and GPS-scale sanity | D, descriptive |
| Round-trip ≤ 1.16e-16; B vs C ≤ 2.31e-16 | N, descriptive |
| Metadata validation (B, C) detects the injected metadata/numeric errors that bare SI (A) misses | N, descriptive, synthetic pilot |
| QESI triad adds no detectable error-detection or accuracy benefit over SI + identical metadata (null B vs C) | N, descriptive, synthetic pilot |
| Any QESI accuracy gain, new physics or coherence coupling | none claimed; H at most, not supported |
No **E** claims.

## 8. Dual-track backlog (updated)
### Track A — A1 (this PR)
* Question: can typed records, covariance and validation be implemented, and does the triad add value beyond metadata? Contribution: A1 schema plus pilot three-arm harness.
* Status: implemented and tested locally. Independent review pending (Claude: conventions, covariance, tolerances; ChatGPT: benchmark design and integration).
* Blockers: Q-006 open (convention must be declared).
### Track A — next
* A2: independent reference calculations (ERFA/Astropy, SPICE) and published uncertainty budgets. External packages would be a dependency decision.
* A3: independently evaluated held-out injections, including silent numeric errors not visible in metadata; measure runtime, effort and uncertainty coverage.
### Track B — B0
* Hardened readiness gates implemented (this PR). 22-field transcription is blocked on source access (Q-005).
### Track B — next
* B1 formal gates only after sources are authorized. Any lattice work without recovered originals is a reconstruction.

## 9. Limitations
* Local runs only. No CI.
* Pilot benchmark with the limitations in §3.3.
* Illustrative environment parameters, not ephemerides.
