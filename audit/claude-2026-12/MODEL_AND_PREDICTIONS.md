# Minimal model, predictions and next milestone

## 1. Minimal viable QESI model

Three layers. Each is usable without the next, and each failure is contained.

### Layer 0: measurement record (standard physics, buildable now)

A quantity is stored as

$$Q=\left(\tilde q,\ [a,b,d],\ \chi_{ref},\ \text{worldline or frame},\ C,\ \Sigma\right)$$

- value q̃ with exponents of (χ_ref, cχ_ref, h/χ_ref)
- χ_ref: a declared **atomic** reference, exact by convention, chosen to suit the problem
- the worldline or frame where it was measured, so proper time comes from the metric
- coherence C, used only in the uncertainty model
- covariance matrix Σ, propagated by standard methods

Rules: units never depend on environment; different proper times cannot be subtracted without a stated comparison protocol; every output can be converted to SI.

### Layer 1: one test field (Hypothesis; auditor's proposal, not found in the record)

This is the smallest extension that gives "the Chronon responds to its environment" a testable meaning. Replace the χ(x) field by a dimensionless φ and let matter couple to a rescaled metric:

$$S=\frac{c^3}{16\pi G}\int d^4x\sqrt{-g}\left[R-2(\partial\varphi)^2-U(\varphi)\right]+S_m\left[\psi,\ A^2(\varphi) g_{\mu\nu}\right],\qquad \chi_{\rm eff}\equiv\chi_{ref}A(\varphi).$$

- One extra degree of freedom, correct-sign kinetic term, generally covariant, reduces to GR as A′ → 0.
- Field equations: $\Box\varphi=\tfrac14U'-\frac{4\pi G}{c^4}\alpha T$, where $\alpha=d\ln A/d\varphi$ and T is the matter trace. Total stress-energy is conserved.
- With λ_eff = cχ_eff, Chronon and Luxel become the scalar and the metric. Quantel follows. The core reduces from 76 components to 11.
- **It is not new.** It is scalar-tensor gravity, as in [Damour & Esposito-Farèse 1992](https://doi.org/10.1088/0264-9381/9/9/015) (not read in full). QESI would have to *predict* A(φ) to add anything.

If A is universal, local clock comparisons at one place show nothing. To make different clock types disagree, the coupling must differ by species: $\nu_i\propto1+\kappa_i \varphi$. That violates the equivalence principle and is tightly bounded. (In P2 below, Δκ absorbs the strength with which the Sun sources φ.)

### Layer 2: one coherence coupling (Hypothesis; auditor's proposal)

$$\nu(C)=\nu_0\left[1+\kappa_C(1-C)\right]$$

Standard physics gives κ_C = 0 after known systematic shifts are removed. This is the simplest version of "coherence affects the Chronon" that can fail a test.

**Leave out for now:** the other fields, until each has units, a type, an action and an observable.

## 2. Falsifiable tests

**None of these is currently a QESI prediction.** The record contains no derived coupling values. They are the places where a QESI coupling, once stated, would show up. "Baseline" is what established theory gives.

| ID | Hypothesis | Baseline | Present sensitivity | Experiment | Falsified when |
|---|---|---|---|---|---|
| P1 | Universal χ field, strength α₀: $\gamma_{PPN}-1=-2\alpha_0^2/(1+\alpha_0^2)$ | 0 | Cassini: (2.1 ± 2.3)×10⁻⁵, so α₀² ≲ 1.25×10⁻⁵ at 2σ | Radio light-time past the Sun | QESI's derived α₀² exceeds the bound |
| P2 | Clock types respond differently: $\Delta\ln(\nu_A/\nu_B)=\Delta\kappa \Delta U/c^2$ | 0 | Yb⁺ clocks: coupling of the fine-structure constant to solar potential (14 ± 11)×10⁻⁹ | Two co-located optical clocks over a year. The solar potential varies by ±1.65×10⁻¹⁰, so a 10⁻¹⁸ ratio reaches Δκ ≈ 6×10⁻⁹ | Annual amplitude consistent with 0 below the predicted Δκ |
| P3 | Redshift departs from GR: $\Delta\nu/\nu=(1+\alpha)\Delta U/c^2$ | α = 0 | Galileo satellites: (0.19 ± 2.48)×10⁻⁵ | Clock on an eccentric orbit; tower or height comparisons (1.09×10⁻¹⁶ per metre) | Predicted α lies outside the measured interval |
| P4 | Coherence shifts frequency: κ_C ≠ 0 | 0 | No dedicated bound found; I did not search for one systematically | One clock, contrast varied by 0.5 in random order, by **two independent methods** (added dephasing; longer interrogation). At 10⁻¹⁸ this reaches κ_C ≈ 2×10⁻¹⁸ | Shift consistent with 0, or the two methods disagree (then it is a systematic) |
| P5 | Discrete χ gives energy-dependent light speed | None | Linear term: E_QG,1 > 7.6 E_P (GRB 090510) and about 10 E_P (GRB 221009A). Quadratic: about 6×10⁻⁸ E_P | Gamma-ray burst timing | A derived linear coefficient of order one at the Planck scale is **already excluded**. A quadratic one is far from tested |
| P6 | Gravity affects interference beyond proper time | $V=\left\lvert\cos\left(\Delta E g \Delta h T/2\hbar c^2\right)\right\rvert$ | Not yet a precision test in this record | Clock in a height superposition. For strontium the first zero is at Δh·T ≈ 10.7 m·s; at 1 m·s V = 0.989 | V follows the baseline within the predicted QESI deviation |
| P7 | Observer (Psyel) coupling alters remote statistics | Remote marginals unchanged | No-signalling is a theorem of quantum mechanics | Bell setup with random remote settings | Marginals do not depend on the remote setting. Any claim of faster-than-light information must predict a nonzero, stated effect here |

Sources: P1 value as reported in [1607.02356](https://arxiv.org/abs/1607.02356), original [Bertotti et al. 2003](https://doi.org/10.1038/nature01997) (not read in full); my α₀² limit agrees with the published [1.25×10⁻⁵](https://arxiv.org/abs/2305.06752). P2 [Lange et al. 2021](https://doi.org/10.1103/PhysRevLett.126.011102). P3 [Delva et al. 2018](https://doi.org/10.1103/PhysRevLett.121.231101). P5 [Vasileiou et al. 2013](https://doi.org/10.1103/PhysRevD.87.122001) (not read in full) and [LHAASO 2024](https://doi.org/10.1103/PhysRevLett.133.071501) (not read in full). P6 [Zych et al. 2011](https://doi.org/10.1038/ncomms1498).

**Best first test.** P4. It is specific to the "coherence-aware" idea, needs one laboratory, and a null result is informative. Its main danger is that anything that lowers contrast, such as collisions or stray light, also shifts the clock for ordinary reasons. That is why two methods are required.

**Rule for all of them.** State the coupling value and sign from a derivation *before* looking at data. A coupling fitted afterwards is a limit, not a prediction.

## 3. Recommended next milestone

### Gate 0: sources

Deposit the six manuscripts unchanged with hashes, then check PR #1's transcription against them. **Decide the licence first:** the repository is public and under MIT, so depositing them there would normally release them on those terms.

### Milestone 1: cross-environment clock benchmark

Build Layer 0 as a small tested library, and show that it reproduces standard results before any QESI correction exists.

| Test | Target | Pass |
|---|---|---|
| Dimensionless invariance over 10³ random χ_ref | No change | < 10⁻¹² relative |
| Boost composition, and boost with inverse | Identity | < 10⁻¹² |
| GPS net clock offset | +38.58 μs/day | within 0.01 |
| Height shift at 9.81 m/s² | 1.0915×10⁻¹⁶ per m | within 10⁻¹⁹ per m |
| Circular orbit at r = 10GM/c² | √0.7 | < 10⁻¹² |
| Photon Doppler, all angles | −p·u | < 10⁻¹² |
| Ramsey optimum | T = 1/(2Γ) | < 10⁻³ |
| SI → QESI → SI round trip | Identity | < 10⁻¹⁴ |

**The comparison that matters.** Run the same Earth, Moon, Mars and deep-space clock problems through (a) the QESI library and (b) a plain SI workflow using an established relativistic-timing package. Plant known mistakes: wrong frame, h for ℏ, coordinate for proper time. Compare numerical error, uncertainty coverage, and how many planted mistakes each catches.

**Decide in advance:**

- If the numbers agree and QESI catches more mistakes, it has a demonstrated, honest benefit as a *tool*.
- If they agree and it catches no more, the measurement layer adds nothing over existing software.
- If they disagree, there is a bug. It is not a discovery.

Only then add α₀, Δκ and κ_C as parameters defaulting to zero.

**Not recommended yet:** simulating the 22-field theory. Without an action, results would reflect the programmer's choices.

## References

Numbers above were taken from the open full-text versions of Delva, Lange, Huelga, Zych and Boulanger, read through an automated summary. The others were seen as abstracts, records or as quoted by later papers. G and its uncertainty are the CODATA 2022 values ([Mohr et al. 2025](https://doi.org/10.1103/RevModPhys.97.025002), not read in full), entered by hand and not checked against the NIST page, which did not load. The 7.6×10⁻²¹ comparison uncertainty behind "10⁻¹⁸ and below" is from [Bothwell et al. 2022](https://doi.org/10.1038/s41586-021-04349-7) (not read in full).
