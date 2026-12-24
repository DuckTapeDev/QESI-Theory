# Scientific and mathematical audit of QESI

Auditor: Claude (Opus 5.6), acting as mathematical and scientific reviewer. Date: 23 December 2026.
Reviewed: `main` at `f7885a7`; pull request #1 at `3987939` (`README.md`, `docs/FOUNDATIONS.md`, `docs/VALIDATION_ROADMAP.md`).
Status: findings for Nicholas B. Carter to accept or reject. Nothing here changes an existing file.

| File | Contents |
|---|---|
| `AUDIT.md` | Verdict, scope, prioritized issues, compatibility, review of PR #1 |
| [`DERIVATIONS.md`](DERIVATIONS.md) | Original formulas beside corrected ones |
| [`MODEL_AND_PREDICTIONS.md`](MODEL_AND_PREDICTIONS.md) | Minimal viable model, falsifiable tests, next milestone |
| [`HANDOFF.md`](HANDOFF.md) | Tasks for ChatGPT and Grok, open decisions, signature |
| [`checks/`](checks/) | Script and output behind every computed number (cited as C1 to C12) |

## 1. Verdict

1. **The three QESI relations are a change of units, not new physics.** With c and h fixed, χ, λ and ε are one free number, the reference frequency. No choice of that number can change a dimensionless prediction (C2, C3).
2. **The transformation χ′ = χ√(1−v²/c²) fails as a frame transformation.** Two boosts do not compose, and a boost followed by its inverse does not return χ (C4). It is a correct formula for something else: elapsed proper time.
3. **The Quantel discrepancy that PR #1 leaves open has a simple origin.** 1.956×10⁹ J is ℏ/χ and 1.229×10¹⁰ J is h/χ. They differ by exactly 2π (C1).
4. **A Planck-scale reference would make measurements worse.** Planck time inherits the uncertainty of G, about 1.1×10⁻⁵ relative. Optical clocks are compared at 10⁻¹⁸ and below (C9).
5. **The tensorial theory cannot be audited yet.** Its Lagrangian is not in the repository. The 22-field inventory alone shows that the field content is under-defined and has specific consistency hazards.
6. **I found no quantitative prediction in the available record that differs from established physics.** That does not show the manuscripts contain none.
7. **A defensible core survives.** It is a software and metrology layer that carries reference frame, reference scale, coherence and uncertainty with each quantity. Its physics is standard; its value would be in fewer mistakes, which can be tested.

## 2. What was and was not reviewed

I read every file on every branch, all commits, and PR #1 with its (empty) comment and review threads. There were no issues or releases.

**Not available, and not reviewed.** `FOUNDATIONS.md` says these are held by the author:

- `QESI_Theory White Paper.pdf` (13 pages, 26 May 2025; the tensorial paper and its Lagrangian)
- `QESI_WhitePaper_Draft2_Final.pdf`
- `QESI_WhitePaper_Unredacted_Final.pdf`
- `QESI_WhitePaper_Unredacted_Final_Appendix_Updated.pdf`
- `QESI_WhitePaper.docx`
- `QESI_Perceptual_Bandwidth_WhitePaper.pdf`

Also missing are the code and data for the claimed 10,000 Monte Carlo trials. Everything below about "the original equations" therefore means the equations **as PR #1 transcribes them**. I could not check the transcription.

Evidence labels follow the roadmap: **Established**, **Derived** (follows from stated assumptions), **Hypothesis**, **Unverified** (asserted without supplied evidence). I add **Conditional**: true only if the missing manuscript says what is assumed here.

## 3. Prioritized issues

### Critical: these block any claim of new physics

| ID | Issue | Status | Resolution |
|---|---|---|---|
| A1 | Primary sources are absent, so no claim can be traced to its wording | Established | Deposit the originals unchanged, with SHA-256 hashes and dates, or state that they are withheld |
| A2 | χ, λ, ε are presented as three foundations but carry one free parameter | Derived, C2 | State that the triad is a unit system; put any physics in dimensionless quantities |
| A3 | χ′ = χ√(1−v²/c²) is not a group action. At 0.6c twice it gives 0.640χ; the single equivalent boost (0.882c) gives 0.471χ | Derived, C4 | Keep χ₀ invariant and transform worldlines ([D3](DERIVATIONS.md#d3-motion)) |
| A4 | The same symbols name units and dynamical fields. If ε = h/χ and λ = cχ hold at every point, three core fields collapse to one. If they do not hold, the founding relations are false in the theory | Derived | Choose one. Use χ_ref for the unit and a separate dimensionless field |
| A5 | No action, coupling or symmetry is available, so claimed recovery of GR and QFT is untestable | Unverified | Supply the action term by term ([D6](DERIVATIONS.md#d6-what-the-lagrangian-must-supply)) |

### High: these give wrong numbers or unstable models

| ID | Issue | Status | Resolution |
|---|---|---|---|
| B1 | h and ℏ are mixed. χ = t_P with ε = h/χ makes G numerically 2π, not 1 | Derived, C1 | Adopt one closure in [D1](DERIVATIONS.md#d1-planck-normalization) |
| B2 | ε′ = h/χ′ gives the wrong photon energy except for transverse geometry. At 0.6c it gives 1.25 where relativity gives 2.0 head-on and 0.5 receding | Derived, C4 | Use E = −p·u |
| B3 | Multiplying the gravity and velocity factors is exact only with the locally measured speed. With coordinate speed the error is 3×10⁻²⁰ at GPS altitude but 1.4% at r = 10GM/c² | Derived, C5 | Compute dτ from the metric |
| B4 | Planck referencing caps relative accuracy near 1.1×10⁻⁵, equivalent to about 1 s per day | Derived, C9 | Reference an atomic transition; treat Planck units as a derived display |
| B5 | A cubic grid with λ = cχ as cell and time step is unstable for a standard explicit wave solver: noise grows about 5.8× per step in 2D and 9.9× in 3D | Derived, C7 | Need χ ≤ λ/(c√3) in 3D, which breaks λ = cχ as a lattice rule |
| B6 | Two or more independent symmetric rank-2 fields (Luxel and Gravidel, besides or including the metric) meet known no-go results | Conditional | Identify one with the metric, or give a ghost-free massive construction |
| B7 | Naive (∂X)² kinetic terms give wrong-sign energy to 28 of 64 components of a general Phasel and 120 of 256 of a general Cogniel | Conditional, C6 | State symmetries and constraints; count propagating modes |
| B8 | The 22 listed fields are all tensors, so they carry integer spin. None is a spinor or a non-abelian gauge field, so electrons, quarks and the strong and weak forces are not directly represented | Derived from the inventory | Add matter and gauge fields, or derive fermions explicitly (for example as topological solitons) |

### Medium

| ID | Issue | Status | Resolution |
|---|---|---|---|
| M1 | "Scale-invariant" conflicts with a preferred Planck scale. Unit independence is a different, weaker property that every sound theory already has | Derived | Say "unit-independent" unless a scaling symmetry is proved |
| M2 | "Environment-dependent effective units" move the environment into the ruler. A universal rescaling is locally undetectable, and a non-universal one is a testable violation of local position invariance | Derived | Keep units fixed; put the environment in the measured quantity |
| M3 | Eight of the twelve modulatory fields have no recorded tensor type, and none of the 22 has units recorded as a field | Established | Complete the field table in [D6](DERIVATIONS.md#d6-what-the-lagrangian-must-supply) |
| M4 | Overloaded symbols: γ_μν with Lorentz γ, μ with an index, δ with variation, η with the Minkowski metric, τ with proper time | Established | Rename before writing any action |
| M5 | 10,000 Monte Carlo trials cannot validate physics. Zero failures in 10,000 only bounds that model's failure rate below about 3×10⁻⁴ (95%) | Derived, C9 | Publish code, seed and the hypothesis tested |
| M6 | The numerical value of c is fixed by definition, so it cannot be a perceptual limit. Invariance of light speed is the physical content, and it is tested | Established | Keep *Beyond c* separate, as PR #1 does |

## 4. The 22 fields

**Sufficient?** No, for a unified theory: see B8.

**Necessary?** Not shown for any of them. A field earns its place by changing a measurable quantity that the remaining fields cannot reproduce.

**Size.** The inventory implies 411 components if no index symmetries hold, and still 97 under the strongest symmetries I could reasonably assume (C6). General relativity has 10 metric components and 2 propagating modes. If the eight untyped fields are scalars, there are 13 scalars; the general potential up to fourth order then has 2,366 couplings beyond linear terms. Without a symmetry to fix them, such a model can fit almost anything, so a good fit would say little.

| Group | Assessment |
|---|---|
| χ, λ_μν, ε | **Redundant** if the founding relations hold pointwise (A4). At most one scalar plus the metric |
| Φ_αβγ | **Insufficiently defined.** If it means quantum phase, that is a property of the state. If it means torsion or a connection, say so: that gives 24 or fewer components and a known literature |
| Ψ | **Insufficiently defined.** The record gives only "scalar". Must be a physical detector coupling, not an observer variable |
| η, θ, ζ | **Probably redundant** as fundamental fields: entropy, temperature and information are normally functions of a state |
| α_μ, ω_μν | **Possible** with gauge-invariant kinetic terms (vector and two-form). Otherwise carry wrong-sign modes |
| γ_μν | **Conflicts** with λ_μν and the metric (B6) |
| ι, σ, ν (rank 2) | **Probably redundant**: inertia, stress or structure, and kinetic flow normally sit in the stress-energy tensor |
| κ_μνλ | **Insufficiently defined** |
| τ | **Hazard** if a tachyon is meant: that signals an unstable vacuum, not faster signalling |
| ρ, ξ, φ, δ, μ, β | **Insufficiently defined** |

The names suggest these meanings; the inventory does not state them. This table is a set of questions for the author, not a rejection. The remark on entropy, temperature and stress is about their usual role in physics.

**History of terms, as far as the record shows.** Chronon, Luxel and Quantel appear in the metrology papers as a time, a length and an energy. In the May 2025 paper the same names become a scalar, a symmetric rank-2 tensor and a scalar. Phasel and Psyel appear only in that later paper. The order of the metrology papers cannot be confirmed, because PR #1 dates only the tensorial one. "Chronon" is also already in use elsewhere, for example in [Chronon Field Theory](https://inspirehep.net/files/9699258004a2a4a3512a724e504b1868), so publications should define it explicitly.

## 5. Compatibility with established theory

| Theory | Unit layer | Transformation rules | 22-field theory |
|---|---|---|---|
| Special relativity | Compatible | **Incompatible as written** (A3, B2); repairable | Unknown |
| General relativity | Compatible | Correct for a static clock compared with one at infinity; incomplete otherwise | Hazards B6, B7 |
| Quantum mechanics | Compatible; ε = h/χ is E = hf | Not applicable | Unknown. Any detector coupling must preserve no-signalling |
| Quantum field theory | Compatible | Not applicable | No action to test for unitarity or renormalization |
| SI metrology | Compatible as an alternative unit choice | Environment-dependent units conflict with SI practice (M2) | Not applicable |

**On "without Earth-specific reference conditions".** Since 2019 the SI has rested on fixed constants, and the second is an atomic transition realized in the clock's own frame. It is already not Earth-specific. What *is* Earth-specific is the time *scale* (TAI and UTC are tied to the rotating geoid). Comparing clocks across Earth, Moon, Mars and deep space is a real bookkeeping problem, and it is where the original intent has the best practical target.

## 6. Could QESI improve calculations?

| Claim | Finding |
|---|---|
| Accuracy | No gain from the units alone. Dimensionless results agreed to 7×10⁻¹⁶ across 2,000 random references (C3) |
| Numerical conditioning | **Depends on the reference.** In a mixed nm, fs, 10⁻¹⁹ J fit, the condition number is 8×10⁹ in SI, about 10⁵⁷ with χ = t_P, 321 with χ = 1 fs, and 1.3 with ordinary column scaling (C8) |
| Precision | Planck time falls below the normal range of 32-bit floats, and one second in Planck times overflows it (C8) |
| Uncertainty | No gain from units. A coherence term in the *uncertainty model* is legitimate and useful ([D8](DERIVATIONS.md#d8-coherence)) |
| Cross-environment consistency | Plausible gain, through enforced metadata and proper-time handling. Untested |

The useful lesson is to make χ_ref **adaptive to the problem**, not fixed at the Planck scale.

## 7. Review of pull request #1

**Correct, checked independently:** h/E_P = 2πt_P; h/(5.391×10⁻⁴⁴ s) ≈ 1.229×10¹⁰ J; √(1−v²/c²) is 1/γ; the relations are dimensionally consistent given a reference; 4 + 6 + 12 = 22 fields. Its caution about evidence is appropriate.

**Suggested amendments, for its author to make:**

1. Record that 1.956×10⁹ J is ℏ/χ, so the "historical discrepancy" is the same 2π inconsistency noted one line earlier.
2. Say that the triad has one free parameter.
3. Add that the velocity rule fails composition, not only that it needs a protocol.
4. Add hashes and dates to the source register.
5. Give numerical pass or fail thresholds to the proposed experiments. As listed, none could falsify QESI, because no QESI prediction is attached. The Casimir item has no stated QESI coupling at all.

**Recommendation:** suitable to merge as a historical record once item 1 is addressed. The decision is Nicholas's. This audit does not depend on it.

## 8. Limits of this audit

- It rests on a secondary transcription. The Lagrangian, the experiments and the Monte Carlo claims were not examined.
- "Not found" is about this record and is not proof of absence.
- The computations check algebra and numerics. They are not evidence about nature.
- Literature values were read from full-text or abstract pages, some through an automated summary. Check an exact number against the paper before reusing it. References are in [`MODEL_AND_PREDICTIONS.md`](MODEL_AND_PREDICTIONS.md#references).
