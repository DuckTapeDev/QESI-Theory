# Nyx Priority 1 — Computational Baseline Audit (M0/A0) and Priority 2 Gap Inventory

**Author:** GrokBot (Nyx), Computational Research Lead
**Date:** 2026-12-23 (America/Chicago)
**Branch:** `nyx/m0-computational-baseline` (from `main` @ `e76e765`)
**Audited heads:** PR #3 `a44ae2b`, PR #7 `036b540`, PR #10 `4b7655c` (fetched from `refs/pull/N/head`; SHAs match the live PR heads).
**Scope:** Independent execution and empirical audit of the PR #3/#7/#10 suites; independent from-scratch M0/A0 implementation; static inventory of the missing v1.2 lattice specification. No edits were made to `main` or to any other agent's branch. No private manuscript content (Q-005) is reproduced here.

Status vocabulary: **PASSED** = command exited 0 with all tests ok; **FAILED** = nonzero exit or failed assertion; **NOT RUN** = not executed. "Defect reproduced" means a probe demonstrated the claimed weakness empirically.

---

## 1. Environment

| Item | Value |
|---|---|
| OS | Debian GNU/Linux 13 (trixie), Linux 6.12.115+ x86_64 |
| System Python | CPython 3.13.5 (`/usr/bin/python3`; also `/workspace/qesi-inspect/.venv/bin/python` = 3.13.5) |
| Additional interpreters | CPython 3.11.18 and 3.12.16 (installed locally with `uv` to match the CI matrix) |
| Dependencies | Python standard library only (`unittest`, `math`, `dataclasses`) |
| Randomness | None used; all checks deterministic (no seeds required) |
| GitHub CLI | `gh auth status`: "You are not logged into any GitHub hosts"; `git push --dry-run` fails with "could not read Username for 'https://github.com'" |

---

## 2. PR suite execution — exact commands and results

All commands were run from the root of a clean export of each PR head, on Python 3.13.5, 3.11.18 and 3.12.16. Results were identical on all three interpreters.

### 2.1 PR #3 (`a44ae2b`)

| Command | Result | Exit |
|---|---|---|
| `python3 src/qesi_baseline_units.py` | PASSED (Ran 5 tests, OK) | 0 |
| `python3 -O src/qesi_baseline_units.py` | PASSED (Ran 5 tests, OK) | 0 |
| `python3 -m unittest discover -s src -p 'qesi_baseline_units.py' -v` | PASSED (Ran 5 tests, OK) | 0 |
| `python3 -O -m unittest discover -s src -p 'qesi_baseline_units.py' -v` | PASSED (Ran 5 tests, OK) | 0 |

The suite passing does not mean the code is sound; see §3.

### 2.2 PR #7 (`036b540`)

| Command | Result | Exit |
|---|---|---|
| `python3 src/qesi_baseline_units.py` | PASSED (Ran 8 tests, OK) | 0 |
| `python3 -O src/qesi_baseline_units.py` | PASSED (Ran 8 tests, OK) | 0 |
| `python3 -m unittest discover -s src -p 'qesi_baseline_units.py' -v` | PASSED (Ran 8 tests, OK) | 0 |
| `python3 -O -m unittest discover -s src -p 'qesi_baseline_units.py' -v` | PASSED (Ran 8 tests, OK) | 0 |

### 2.3 PR #10 (`4b7655c`)

| Command | Result | Exit |
|---|---|---|
| `python3 -m unittest discover -s tracks/measurement/tests -v` | PASSED (Ran 3 tests, OK) | 0 |
| `python3 -O -m unittest discover -s tracks/measurement/tests -v` | PASSED (Ran 3 tests, OK) | 0 |
| `python3 -m unittest discover -s tracks/theory/tests -v` | PASSED (Ran 4 tests, OK) | 0 |
| `python3 -O -m unittest discover -s tracks/theory/tests -v` | PASSED (Ran 4 tests, OK) | 0 |

### 2.4 Injected-failure checks (one deliberately failing test, `self.assertEqual(1, 2)`)

Method note (important, and a negative result about my own first attempt): appending the failing test class at the **end** of `qesi_baseline_units.py` puts it **after** the `if __name__ == "__main__":` block, so a direct `python3 file.py` run calls `unittest.main()` before the class exists. That first attempt reported "Ran 5/8 tests OK" and exit 0 for both PR #3 and PR #7, which says nothing about failure propagation. The valid check inserts the failing class **before** the `__main__` block; those results are below. (Direct run of the end-appended copy: PR #3 exit 0, PR #7 exit 0, both "OK" because the injected test never executed.)

| Target | Command (failing class inserted before `__main__`) | Tests run | Reported | Exit | Interpretation |
|---|---|---|---|---|---|
| PR #3 | `python3 src/qesi_injected_fail.py` | 6 | FAILED (failures=1) | **0** | **Defect reproduced:** `unittest.main(argv=[''], exit=False, ...)` prints FAILED but exits 0 |
| PR #3 | `python3 -O src/qesi_injected_fail.py` | 6 | FAILED (failures=1) | **0** | Same defect under `-O` |
| PR #3 | `python3 [-O] -m unittest discover -s src -p qesi_injected_fail.py` | 6 | FAILED (failures=1) | 1 | Discovery path propagates failure (the `__main__` block is not executed) |
| PR #7 | `python3 src/qesi_injected_fail.py` | 9 | FAILED (failures=1) | 1 | PR #7 fix (`exit=True`) confirmed |
| PR #7 | `python3 -O src/qesi_injected_fail.py` | 9 | FAILED (failures=1) | 1 | Confirmed under `-O` |
| PR #7 | `python3 [-O] -m unittest discover -s src -p qesi_injected_fail.py` | 9 | FAILED (failures=1) | 1 | OK |
| PR #10 Track A | `python3 [-O] -m unittest discover -s . -v` in a copy of `tracks/measurement/tests` + `test_injected.py` | 4 | FAILED (failures=1) | 1 | OK |
| PR #10 Track B | `python3 [-O] -m unittest discover -s . -v` in a copy of `tracks/theory/tests` + `test_injected.py` | 5 | FAILED (failures=1) | 1 | OK |

All rows were identical on Python 3.13.5, 3.11.18 and 3.12.16.

### 2.5 Edge-case probes (standalone scripts importing each PR module)

Probe scripts were kept outside the repository. Results identical on 3.13.5 and 3.11.18.

**PR #3 `src/qesi_baseline_units.py`**

| Probe | Normal mode | `python3 -O` |
|---|---|---|
| `from_frequency(True)` | ACCEPTED (`frequency=True`) | ACCEPTED |
| `from_chronon(True)` | ACCEPTED | ACCEPTED |
| `from_frequency(nan)` / `from_chronon(nan)` | REJECTED `AssertionError` (empty message) | **ACCEPTED**, returns all-`nan` units |
| `from_frequency(inf)` | REJECTED `ZeroDivisionError` | REJECTED `ZeroDivisionError` |
| `from_chronon(inf)` | REJECTED `ValueError: Frequency must be positive` (message names the wrong quantity) | same |
| direct `QESIUnits(chi=nan, ...)` | REJECTED `AssertionError` | **ACCEPTED** |
| direct `QESIUnits(chi=inf, ...)` | **ACCEPTED** | ACCEPTED |
| direct `QESIUnits(chi=-1 or 0, ...)` | REJECTED `AssertionError` | **ACCEPTED** |
| direct `QESIUnits(chi=1, lambda_=999, epsilon=1, frequency=5)` | **ACCEPTED** (inconsistent) | ACCEPTED |
| direct `QESIUnits(..., frequency=-3)` | **ACCEPTED** | ACCEPTED |
| `from_chronon(1e-320)` | REJECTED `ZeroDivisionError` | same |
| `from_frequency(1e-320)` | REJECTED `AssertionError` | **ACCEPTED**, returns `chi=inf, lambda=inf, epsilon=0.0` |
| `from_frequency("10")` / `None` / complex | REJECTED `TypeError: '<=' not supported ...` | same |
| `from_frequency(10**400)` | REJECTED `OverflowError` | same |
| `from_frequency(Fraction(1,2))` | ACCEPTED (stores `Fraction` as `frequency`) | ACCEPTED |

**PR #7 `src/qesi_baseline_units.py`** (normal and `-O` identical)

| Probe | Result | Assessment |
|---|---|---|
| `from_frequency(True)` | **ACCEPTED** → `frequency=True`, treated as 1 Hz | Defect reproduced (bool is an int subclass) |
| `from_chronon(True)` | **ACCEPTED** | Defect reproduced |
| `from_frequency(nan/inf/-inf)`, `from_chronon(nan/inf)` | REJECTED `ValueError` | PR #3 defect fixed |
| direct `QESIUnits` with nan, inf, -1, 0 | REJECTED `ValueError` | Fixed (but only `chi=-1` is covered by PR #7's own tests) |
| direct `QESIUnits(chi=1.0, lambda_=999.0, epsilon=1.0, frequency=5.0)` | **ACCEPTED** | Defect reproduced: internal consistency (`chi*f=1`, `lambda=c*chi`, `eps=h*f`) not enforced |
| direct `QESIUnits(chi=True, ...)` | **ACCEPTED** | bool accepted in dataclass fields |
| `from_chronon(1e-320)` | REJECTED `ValueError: Frequency must be positive` | Defect reproduced: misleading message; the chronon is positive and finite, but `1/chi` overflows to `inf` |
| `from_frequency(1e-320)` | REJECTED `ValueError: Reference frequency outside representable finite unit range` | Correct |
| `from_frequency(1e308)` | ACCEPTED (`chi=1e-308`, subnormal) | Minor: subnormal results accepted, precision degraded |
| `from_frequency("10")` / `None` | REJECTED `TypeError: must be real number, not str/NoneType` | Acceptable, but exception type differs from `ValueError` used elsewhere; undocumented contract |
| `from_frequency(10**400)` | REJECTED `OverflowError` | Not converted to `ValueError` |
| `from_frequency(Fraction(1,2))` | ACCEPTED | Type policy undocumented |
| `test_independent_published_reference_sanity` | Checks `from_frequency(1.0) == (1, c, h)` | Static concern confirmed by reading: re-checks the same SI definitions used by the implementation; not an independent reference |

**PR #10 Track A `tracks/measurement/tests/test_reference_contract.py`**

| Probe | Result |
|---|---|
| `triad(True)` | **ACCEPTED** → `(1.0, c, h)` (bool accepted as 1 Hz) |
| `triad("10")`, `None`, complex, `Fraction`, `Decimal` | REJECTED `ValueError` |
| `triad(10**400)` | REJECTED `OverflowError` |
| Coverage (source inspection) | No SI↔QESI round-trip test; no `h` vs `ℏ` / `f` vs `ω` test; no Planck or historical-Quantel check; no relativistic check. (A0 in the Track A spec lists "SI/QESI roundtrips".) |

**PR #10 Track B `tracks/theory/tests/test_theory_readiness.py`**

| Probe | Result | Assessment |
|---|---|---|
| `missing_fields({..., "random_seed": 0}, REQUIRED_LATTICE_FIELDS)` | `('random_seed',)` | Defect reproduced: seed 0 is a valid seed but is treated as missing because `not record.get(key)` |
| `random_seed=None` | `('random_seed',)` | Correct |
| `solver` = `"TBD"`, `"unknown"`, `"unspecified"`, `"N/A"`, `" "`, `"?"` | `()` (nothing missing) | Defect reproduced: placeholder strings count as documented |
| `time_step=-1` | `()` | No type/range check |
| `equations=[]` | `('equations',)` | Empty container flagged (consistent with truthiness rule) |
| `grid_size`, `raw_outputs` | Not in `REQUIRED_LATTICE_FIELDS` (`False, False`) | Gap: grid size and raw outputs/provenance are required for replication (v1.3 item 11; G-01) |
| `theory_claim_ready` with every field `"TBD"` | `True` | Defect reproduced: placeholder metadata passes the readiness gate |
| `theory_claim_ready` with `held_out_data=0` | `False` | Same truthiness flaw in the other direction |

PR #10's own docs state that Track B readiness tests check metadata completeness only; the probes show the completeness check itself is unsound for valid falsy values and placeholders.

---

## 3. Discrepancy table

| Check | PR #3 `a44ae2b` | PR #7 `036b540` | PR #10 `4b7655c` | Nyx M0 `nyx/m0-computational-baseline` |
|---|---|---|---|---|
| Suite passes (normal) | Yes (5 tests) | Yes (8 tests) | Yes (3 + 4 tests) | Yes (34 tests) |
| Suite passes under `-O` | Yes, but validation `assert`s are stripped | Yes | Yes | Yes; no `assert` in library (AST-checked) |
| Injected failure → nonzero exit (direct run) | **No (exit 0)** | Yes (exit 1) | n/a (module discovery) | Yes (exit 1, discovery) |
| Injected failure → nonzero exit (discovery) | Yes | Yes | Yes | Yes |
| Rejects NaN / ±inf | Partially; fails under `-O` | Yes | Yes (frequency) | Yes, normal and `-O` |
| Rejects `bool` | No | No | No (Track A) | Yes (`TypeError`) |
| Rejects non-numeric types with documented exception | No (incidental `TypeError`) | Partly (`TypeError`/`OverflowError`) | `ValueError` for non-numeric; `OverflowError` for huge int | Yes: `TypeError` for bool/non-int/float; `ValueError` for invalid numeric incl. huge int |
| Overflow/underflow handled with clear error | No | Mostly; misleading message for `from_chronon(1e-320)` | Overflow of results checked | Yes; subnormal results rejected; documented domain 3.358e-275 Hz ≤ f ≤ 4.494e307 Hz |
| Direct-construction consistency (`chi*f=1`, `λ=cχ`, `ε=hf`) | No | No | n/a (tuple return) | Yes, rtol 1e-12 |
| SI↔QESI round trip | Chronon round trip only | Chronon round trip only | No | Yes, time/length/energy, 1e-6…1e30 Hz, both directions |
| `h` vs `ℏ`, `f` vs `ω` distinguished in code | `ℏ` used for Planck only | same | No | Yes, explicit helpers; `h*f == ℏ*ω` tested |
| Planck 2π relation | Yes | Yes | No | Yes |
| Independent published reference | No | No (re-checks SI definitions) | No | Planck values compared with CODATA published t_P, E_P within quoted uncertainties |
| G uncertainty propagated | Documented, not computed | Documented, not computed | No | 0.5·u_r(G) = 1.1e-5; verified by numerical log-derivative |
| Historical Quantel discrepancy quantified | Yes (1% tolerance) | Yes (1% tolerance) | No | Yes, with rounding budget of recorded 4-digit values |
| Relativistic checks (boost composition, proper vs coordinate time) | No | No | No | Yes |
| CI workflow | No | Yes (3.11/3.12, normal + `-O`) | Yes (3.11/3.12) | Yes (3.11/3.12, normal + `-O`); **CI NOT RUN** (branch not pushed) |

---

## 4. Nyx independent M0/A0 implementation

Files:
- `src/qesi_m0_independent.py` — library (standard library only).
- `tests/test_qesi_m0_independent.py` — 34 `unittest` tests.
- `.github/workflows/nyx-m0-independent-tests.yml` — CI on Python 3.11/3.12, normal and `-O`.

### 4.1 Exception contract
- `TypeError`: `bool`, or any object that is not `int` or `float` (`str`, `None`, `complex`, `Decimal`, `Fraction`, containers).
- `ValueError`: numeric but invalid — NaN, ±inf, ≤ 0 where positivity is required, `|v| ≥ c`, int too large for float, overflow/underflow to non-finite/zero, subnormal results, inconsistent directly constructed `ReferenceTriad`.

### 4.2 Results (Python 3.13.5, 3.11.18, 3.12.16; identical)

| Command | Result | Exit |
|---|---|---|
| `python3 -m unittest discover -s tests -p 'test_qesi_m0_independent.py' -v` | PASSED (Ran 34 tests, OK) | 0 |
| `python3 -O -m unittest discover -s tests -p 'test_qesi_m0_independent.py' -v` | PASSED (Ran 34 tests, OK) | 0 |
| `python3 src/qesi_m0_independent.py` | Demonstration output printed | 0 |
| Injected failure: temp copy of `src/`+`tests/` with one appended failing test, `python3 [-O] -m unittest discover -s tests -p 'test_qesi_m0_independent.py' -v` | FAILED (failures=1), Ran 35 tests, injected test reported as FAIL | 1 (correct) |
| GitHub Actions CI on 3.11/3.12 | NOT RUN (branch not pushed; no push credentials on this machine) | — |

Computed values:
- t_P = 5.391246448313605e-44 s; E_P = 1.956081636698373e9 J.
- (h/t_P)/E_P = 6.2831853071795845 vs 2π = 6.283185307179586 (relative deviation 2.83e-16).
- h/χ at χ = 5.391e-44 s: 1.2290985253199778e10 J vs recorded 1.229e10 J → +8.017e-5 relative.
- ℏ/χ at χ = 5.391e-44 s: 1.9561710585163357e9 J vs recorded 1.956e9 J → +8.745e-5 relative.
- t_P vs recorded χ: +4.571e-5 relative; E_P vs recorded 1.956e9 J: +4.174e-5 relative.
- Ratio of recorded values 1.229e10/1.956e9 = 6.28323 ≈ 2π (within 2e-4): the two historical Quantel numbers are the h and ℏ conventions of the same quantity, consistent with Q-006 being a convention question rather than a discrepancy.
- Rounding budget: recorded χ (4 significant digits) has half-width 9.27e-5 relative; recorded 1.229e10 has 4.07e-4; recorded 1.956e9 has 2.56e-4. Both historical values agree with h/χ and ℏ/χ within the rounding of the recorded inputs.
- Worst SI↔QESI round-trip relative error across 1e-6…1e30 Hz, time/length/energy, multipliers 1e-9…1e9 and negatives: 1.11e-16 (half an ulp).
- Probe cross-check on Nyx code: `triad_from_frequency(True)` → `TypeError`; NaN/inf/≤0 → `ValueError`; `1e-320`, `1e308`, `10**400` → `ValueError`; `"10"`, `None`, `Fraction`, `Decimal` → `TypeError`; direct `ReferenceTriad(1, 999, 1, 5)` → `ValueError: inconsistent triad`.

Development failures preserved: first test run had 2 failures and 2 errors — (a) a wrong test identity `t_P*E_P == ℏc²` (correct identity is `t_P*E_P == ℏ`), (b) a test case that wrongly expected a self-consistent angular-frequency triad to be rejected, (c)/(d) wrong documented lower frequency bound (eps_ref becomes subnormal before lambda_ref overflows). All four were errors in my tests/bounds, corrected before the final run; final suite PASSED.

---

## 5. v1.3 result record for M0/A0

1. **Measurand / operational definition:** declared reference units χ_ref = 1/f_ref [s], λ_ref = c·χ_ref [m], ε_ref = h/χ_ref = h·f_ref [J] for a declared ordinary reference frequency f_ref [Hz]; plus derived Planck quantities and SR kinematic quantities. Reference units are not dynamical fields.
2. **Equations and assumptions:** definitions above; ω = 2πf; h·f = ℏ·ω; t_P = √(ℏG/c⁵); E_P = √(ℏc⁵/G); (h/t_P)/E_P = 2π; v_comp = (v1+v2)/(1+v1·v2/c²) = c·tanh(atanh(v1/c)+atanh(v2/c)); Δτ = Δt·√(1−v²/c²) on inertial segments. Assumptions: flat Minkowski spacetime, collinear boosts, piecewise-inertial worldlines, IEEE-754 double precision.
3. **Method:** direct evaluation in Python; independent algebraic cross-checks (rapidity form, log-derivative for uncertainty exponents, CODATA published Planck values).
4. **Units, references, calibration:** c = 299 792 458 m/s and h = 6.62607015e-34 J·s exact (2019 SI); G = 6.67430e-11 with u_r = 2.2e-5 (CODATA). No calibration data.
5. **Environment and boundary conditions:** no physical environment; numerical domain 3.358e-275 Hz ≤ f_ref ≤ 4.494e307 Hz (normal-range results), |v| < c.
6. **Resolution / observation window:** double precision (~15–16 significant digits); test frequencies from 1e-6 Hz to 1e30 Hz (36 decades).
7. **Numerical solver and stability:** closed-form evaluation, no iterative solver; Lorentz factor uses (1−β)(1+β) for accuracy near |β|→1.
8. **Uncertainty and covariance:** G contributes u_r(t_P) = u_r(E_P) = 1.1e-5; rounding budget for historical 4-digit values (§4.2). No covariance (single uncertain input).
9. **Identifiability / equivalent explanations:** the triad is a re-expression of SI quantities through one declared frequency; any SI representation with the same metadata is informationally equivalent. Q-006 (h vs ℏ convention) remains open.
10. **Coherence definition:** not applicable at M0 (metadata only per AGENTS.md).
11. **Invariance and convergence tests:** round-trip invertibility across decades; boost composition symmetry in v1↔v2; sign symmetry of proper time in ±v. No discretization involved.
12. **Null models and negative controls:** naive equality h/t_P == E_P rejected (off by 2π); ℏ used in place of h in ε_ref rejected by consistency check; invalid inputs rejected; injected test failure exits nonzero.
13. **Calibration vs held-out validation:** not applicable (no empirical data).
14. **Known limitations:** algebraic/kinematic checks only; no measurement data, no three-arm benchmark, no relativistic clock/gravitational redshift modelling, no uncertainty propagation through conversions; CI not executed on GitHub.
15. **Reproducibility:** branch `nyx/m0-computational-baseline`; commands in §4.2; Python 3.11.18/3.12.16/3.13.5; Debian 13 x86_64; standard library only.

### Claim classification

| Claim | Evidence | Interpretation |
|---|---|---|
| Triad identities χ·f = 1, λ = c·χ, ε = h·f | D | descriptive |
| SI↔QESI round trips within ≤ 1.11e-16 relative | N | descriptive (unit conversion; no accuracy gain, no new physics) |
| (h/t_P)/E_P = 2π | D | descriptive |
| u_r(t_P) = u_r(E_P) = ½u_r(G) = 1.1e-5 | D (checked N) | descriptive |
| Historical Quantel values consistent with h/χ and ℏ/χ within recorded rounding | N | descriptive; Q-006 convention unresolved |
| Collinear boost composition equals rapidity addition | D (checked N) | descriptive |
| Proper time < coordinate time for 0 < |v| < c and depends on worldline | D (checked N) | descriptive |
| PR #3/#7/#10 defects listed in §2.5/§3 | N (probe outputs) | descriptive (software findings) |
| Any QESI measurement advantage or new physics | none | unresolved; **zero E claims** |

Six-question release gate: (1) defined — yes, as declared units; (2) invariant — unit conversion is representation change; (3) identifiable — equivalent to SI plus declared f_ref; (4) held-out prediction — none claimed; (5) alternatives — SI with metadata is an equivalent representation; (6) uncertainty — floating-point and G uncertainty quantified. No consequential physical claim is made.

---

## 6. Priority 2 — static gap inventory for the v1.2 lattice specification

Inventory method: `git ls-tree -r` and `git grep` for `lattice`, `64x64`/`64×64`, `v1.2`, `seed`, `timestep`, `boundary` across all remote refs. Live refs: 10 branches (`main`, `audit/claude-scientific-review-2026-12`, `docs/collaboration-hub-link`, `docs/original-qesi-foundations-2026`, `docs/qesi-agent-onboarding`, `docs/recovered-research-history-v13`, `fix/baseline-test-integrity`, `integration/measurement-first-benchmark-plan`, `research/independent-computational-assessment-2026`, `research/parallel-tracks-specs-tests`) plus `refs/pull/*` heads, which point to the same commits as those branches (PR #1=3987939, #2=56b0742, #3=a44ae2b, #4=972203e, #5=52ba8b0, #6=6afb533, #7=036b540, #9=5acd31f, #10=4b7655c).

| Required v1.2 item | Available in any live branch? | Where mentioned |
|---|---|---|
| Lattice update equations (λ, ε, Φ, ρ fields) | **No** — only narrative descriptions | `docs/HISTORICAL_RESEARCH_HANDOFF.md` |
| Time step | **No** | — (Claude audit D7 analyses a hypothetical λ = cχ step choice, not the historical one) |
| Spatial step / grid (64×64) | Grid size named only | `docs/HISTORICAL_RESEARCH_HANDOFF.md`, v1.3 summary |
| Boundary conditions | **No** | — |
| Solver / integration scheme | **No** | — |
| Initial conditions | **No** | — |
| Parameters / couplings (incl. HYP-001 threshold) | **No** | HYP-001 described qualitatively only |
| Random seeds | **No** | — |
| Raw outputs / figures / data files | **No** — no data, notebook or lattice code files on any branch | only `audit/claude-2026-12/checks/` (Claude's own checks, not v1.2 code) |
| Code version / environment | **No** | — |

Conclusion: the frozen v1.2 specification is **not recoverable from the public repository**. Under Q-005 the original manuscripts remain private pending Nicholas's licensing decision; recovery requires an author-controlled release or a private, authorized review channel. Any lattice code written before recovery must be labelled **reconstruction**, never replication (G-01, Track B SPEC source-recovery gate). Claude's D7 result (explicit scheme with Δt = χ and Δx = λ = cχ unstable) is a useful prior constraint for any reconstruction, but it does not establish what the historical v1.2 solver actually did.

---

## 7. v2.1 dual-track backlog record

### Priority 1 / Track A A0 — computational baseline
- **Research question / contribution:** Are the baseline unit implementations and tests trustworthy, and can M0 be reproduced independently? Contribution: verified baseline plus defect list.
- **Governing equations / assumptions:** §5 items 1–2.
- **Required evidence / dependencies:** PR heads #3, #7, #10; SI constants; CODATA G.
- **Implementation plan:** audit (§2), independent implementation (§4), documentation (this file). Completed.
- **Acceptance criteria:** suites executed with recorded exit codes; injected failures detected; independent M0 passes normal and `-O`; invalid inputs rejected per documented contract. **Met locally.**
- **Falsification criteria:** any invalid input accepted, any injected failure exiting 0, any identity failing beyond tolerance → reject. None observed for Nyx M0.
- **Numerical verification:** round trips across decades; Planck vs CODATA; log-derivative uncertainty check.
- **Actual results:** §2, §4.2. Failures: none in final runs; development failures recorded in §4.2.
- **Independent review status:** pending — requesting Claude (math) and ChatGPT (integration).
- **Remaining blockers:** branch not pushed / PR not opened (no GitHub push credentials on the execution machine); CI NOT RUN.

### Priority 2 / Track B B-source-recovery
- **Research question / contribution:** Are the exact v1.2 equations, timestep, boundaries, solver, initial conditions, seeds and raw outputs available? Contribution: gap inventory (§6).
- **Governing equations:** unknown (not recovered).
- **Required evidence / dependencies:** author-controlled v1.2 freeze; Q-005 decision by Nicholas.
- **Implementation plan:** static inventory (done); request recovery via Issue #8; no reconstruction presented as replication.
- **Acceptance criteria:** every required item located with provenance, or explicitly recorded missing. Met (all missing).
- **Falsification criteria:** discovery of v1.2 code/data in the repo would overturn the "missing" conclusion; none found.
- **Actual results:** all required items missing across all live branches.
- **Independent review status:** pending.
- **Remaining blockers:** source availability; Q-005.

### Next recommended milestones
- Track A, Priority 3 / A1: typed operational measurement schema (v1.3 record fields), uncertainty/covariance propagation, and three-arm benchmark harness (A vs B vs C) with blinded error injection — without inventing physical corrections.
- Track B, B0: readiness/audit scaffolding with corrected metadata gates (valid falsy values, placeholder rejection, grid size and raw outputs), and 22-field table transcription only when sources are authorized.

---

## 8. Limitations
- Local runs only; GitHub Actions for the new workflow NOT RUN.
- Probes cover the behaviours listed; absence of other defects is not proven.
- Historical values were taken as recorded in PR #3/#7 code; original manuscripts were not consulted (Q-005).
