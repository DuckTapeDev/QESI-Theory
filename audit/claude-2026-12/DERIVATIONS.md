# Corrected derivations

Each section gives the original formulation (as transcribed in PR #1), the correction, and what survives. Computed values are from [`checks/results.json`](checks/results.json).

## D1. Planck normalization

**Original.** χ = t_P ≈ 5.391×10⁻⁴⁴ s with ε = h/χ, and h/E_P treated as t_P. One draft lists ε ≈ 1.956×10⁹ J.

**Analysis.** With $t_P=\sqrt{\hbar G/c^5}$ and $E_P=\sqrt{\hbar c^5/G}$,

$$E_P t_P=\hbar,\qquad \frac{h}{E_P}=2\pi t_P,\qquad \frac{h}{t_P}=2\pi E_P .$$

So 1.956×10⁹ J = ℏ/t_P = E_P, and 1.229×10¹⁰ J = h/t_P = 2πE_P. Both numbers are right for different definitions.

In units (χ, cχ, h/χ) the gravitational constant has the numerical value

$$\tilde G=\frac{G h}{c^5\chi^2}=2\pi\left(\frac{t_P}{\chi}\right)^2 .$$

**Correction.** Choose one closure and use it everywhere:

| Closure | χ (s) | ε (J) | c, action, G in these units |
|---|---|---|---|
| Reduced (recommended for theory) | t_P = 5.391×10⁻⁴⁴ | ℏ/χ = 1.956×10⁹ | c = ℏ = G = 1 |
| Full h | √(hG/c⁵) = 1.351×10⁻⁴³ | h/χ = 4.903×10⁹ | c = h = G = 1 |
| Historical mix | 5.391×10⁻⁴⁴ | h/χ = 1.229×10¹⁰ | c = h = 1, G = 2π |

The mix is a legal unit system, but calling it "the Planck scale" is what caused the conflict. For the metrology layer, where χ is an oscillation *period*, ε = h/χ is correct. If χ is an inverse *angular* frequency, ε = ℏ/χ is correct.

**A consequence for scale invariance.** G̃ depends on χ. Changing the reference changes the numerical strength of gravity in these units, so the triad does not make gravitational physics scale-invariant.

## D2. The triad is one parameter

**Original.** χ = 1/f, λ = cχ, ε = h/χ as three fundamental relations.

**Analysis.** The three units do span time, length and energy (rank 3), so they form a complete mechanical unit system. But with c and h fixed,

$$d(\ln\chi,\ln\lambda,\ln\varepsilon)=(-1,-1,+1) d\ln f ,$$

which has rank 1. Write any quantity as $q=\tilde q \chi^a\lambda^b\varepsilon^d$. In a dimensionless combination the exponents sum to zero and every factor of the unit cancels. Hence no measurement of a pure number can depend on f.

**What survives.** This is a natural unit system (c = h = 1) with an adjustable scale: valid, convenient, not new. The same argument covers "effective units" that rescale together, because a local observer's ruler, clock and energy standard change in step.

## D3. Motion

**Original.** χ′ = χ√(1−v²/c²), with λ′ = cχ′ and ε′ = h/χ′.

**Why it fails as a transformation.** For collinear boosts $\gamma_{12}=\gamma_1\gamma_2(1+\beta_1\beta_2)$, so

$$\frac{1}{\gamma_1\gamma_2}\neq\frac{1}{\gamma_{12}},\qquad \Lambda(-v)\Lambda(v):\ \chi\to\chi/\gamma^2\neq\chi .$$

A Lorentz scalar field transforms as χ′(x′) = χ(x), with no factor at all. So the rule also contradicts the inventory's description of χ as a scalar.

**Correction.** Separate three quantities the original merges:

| Quantity | Expression |
|---|---|
| Proper period of the standard | χ₀, the same for every observer |
| Proper time elapsed on a moving clock | $d\tau=dt\sqrt{1-v^2/c^2}$; tick count $N=\int d\tau/\chi_0$ |
| Period *received* by an observer from a source at angle θ | $\chi_{obs}=\chi_0 \gamma(1-\beta\cos\theta)$ with θ measured in the observer's frame, θ = 0 for direct approach |

The original factor is right for the second row. If it is read as the period of a moving clock seen from the lab, it has the wrong direction: that period is longer, not shorter.

**Energy.** For a photon with momentum p and an observer with velocity u, $E=-p\cdot u$. For an observer moving at β = 0.6 relative to the source:

| Geometry | Relativity | Original ε′ = h/χ′ |
|---|---|---|
| Head-on | 2.00 | 1.25 |
| Transverse (source frame) | 1.25 | 1.25 |
| Receding | 0.50 | 1.25 |

**Length.** λ′ = λ/γ matches contraction only along the motion. Transverse lengths do not change, so one scalar λ′ cannot describe a ruler. A symmetric rank-2 object is the right instinct here, but relativity already has it: the spatial metric $h_{\mu\nu}=g_{\mu\nu}+u_\mu u_\nu/c^2$.

## D4. Gravity

**Original.** χ′ = χ√(1−2GM/(rc²)).

**Domain.** Exact in Schwarzschild geometry for a **static** clock, compared by light signals with a static clock at infinity. For two static clocks,

$$\frac{d\tau_1}{d\tau_2}=\sqrt{\frac{1-2GM/(r_1c^2)}{1-2GM/(r_2c^2)}} .$$

**Correction in general.** $c d\tau=\sqrt{-g_{\mu\nu} dx^\mu dx^\nu}$. For a circular orbit with $x=GM/(rc^2)$ this gives $\sqrt{1-3x}$. The product of the two original factors reproduces it exactly if v is the speed measured by a local static observer, $v^2/c^2=x/(1-2x)$. With the coordinate speed $v^2/c^2=x$ the relative error is $x^2+O(x^3)$.

**Baseline.** The GPS clock offset computed from the metric is +38.58 μs per day, of which the potential contributes +45.68 (C5). Any QESI implementation must reproduce this before adding a correction.

## D5. Kinetic signs

**Claim checked.** For signature (−,+,+,+), the naive term $-\tfrac12\partial_\alpha X_{\mu\ldots}\partial^\alpha X^{\mu\ldots}$ gives each independent component a sign $(-1)^{n_0}$, where $n_0$ is its number of time indices.

| Field type | Components | Wrong sign |
|---|---|---|
| Scalar | 1 | 0 |
| Vector | 4 | 1 |
| Antisymmetric rank 2 | 6 | 3 |
| Symmetric rank 2 | 10 | 3 |
| General rank 3 | 64 | 28 |
| General rank 4 | 256 | 120 |

Wrong-sign modes have energy unbounded below. Known cures are gauge symmetry or tuned constraints: Maxwell or Proca for vectors, field strength H = dB for two-forms, Einstein–Hilbert for one symmetric tensor. This matters only if the manuscript uses such naive terms, which I could not check.

For several massless spin-2 fields, [Boulanger et al. 2001](https://doi.org/10.1016/S0550-3213%2800%2900718-5) show that local, Poincaré-invariant theories with at most two derivatives allow no ghost-free cross-coupling. Adding a mass generically brings back a ghost, as [Boulware & Deser 1972](https://doi.org/10.1103/PhysRevD.6.3368) (not read in full) found; special constructions avoid it.

## D6. What the Lagrangian must supply

I cannot correct a Lagrangian I have not seen. These are the tests it must pass.

1. **Units.** With $S=\frac1c\int d^4x\sqrt{-g} \mathcal L$, every term of 𝓛 is in J/m³. A kinetic coefficient K for a field with unit [X] therefore needs units J m⁻¹[X]⁻²: J/m for a dimensionless field, J m⁻¹ s⁻² for a χ field in seconds.
2. **Field table.** For each field: tensor type, index symmetry, units, kinetic term, mass, couplings, and the observable it changes.
3. **Variation.** Vary every independent field, including the metric; state boundary terms.
4. **Constraints.** If ε = h/χ and λ = cχ hold pointwise, impose them with multipliers or substitute them. Do not vary χ, λ, ε independently.
5. **Symmetries.** Diffeomorphism invariance gives $\nabla_\mu T^{\mu\nu}=0$ on shell. An explicit fixed background, such as a Planck lattice, breaks it.
6. **Degrees of freedom.** Hamiltonian (Dirac) count, and signs of all propagating modes.
7. **Limits.** Show which couplings go to zero to recover GR and the Standard Model, with leading corrections.

As a worked example, for one scalar with $\mathcal L=-\tfrac K2(\partial\phi)^2-V(\phi)$,

$$\nabla_\mu T^{\mu\nu}=\left(K \Box\phi-V'(\phi)\right)\nabla^\nu\phi ,$$

which vanishes exactly when the field equation holds. C10 confirms this symbolically on a Schwarzschild background.

## D7. λ = cχ as a lattice

**Original reading.** If χ and λ are the smallest steps, a grid would use Δt = χ and Δx = λ = cχ.

**Analysis.** The standard second-order explicit scheme for the wave equation obeys

$$\sin^2\frac{\omega\chi}{2}=\sum_{i=1}^{d}\sin^2\frac{k_i\lambda}{2}.$$

At the shortest wavelengths the right side is d. For d > 1, ω is complex and noise grows by $\exp(2 \mathrm{arcosh}\sqrt d)$ per step: 5.83 in 2D, 9.90 in 3D. After 20 steps, noise of 10⁻¹² had grown by about 6×10¹⁴ and 10¹⁹ (C7). In 1D the same scheme is stable and exact, so a 1D test would hide the problem. In 1D a uniform offset in the data can still grow linearly, which is the ordinary solution.

**Correction.** Use Δt ≤ Δx/(c√d). This is a result about one common scheme, not a proof that discrete spacetime is impossible. It does mean λ = cχ cannot be both cell and step there. A fixed lattice also picks a rest frame, so it must be checked against Lorentz-violation limits (P5 in the predictions).

## D8. Coherence

**Original intent.** "Coherence-aware" measurement.

**A defensible form.** Coherence belongs in the uncertainty budget, not in the unit. For Ramsey interrogation of n uncorrelated atoms at contrast C, the phase uncertainty is

$$\sigma_\phi=\frac{1}{C\sqrt n}.$$

With dephasing rate Γ, C = e^{−ΓT}, and for total time t the frequency variance is

$$\sigma_\omega^2=\frac{e^{2\Gamma T}}{n T t},\qquad T_{opt}=\frac{1}{2\Gamma},\qquad \sigma^2_{\omega,min}=\frac{2e \Gamma}{n t}.$$

This agrees with [Huelga et al. 1997](https://doi.org/10.1103/PhysRevLett.79.3865), who also find that maximally entangled atoms reach the same limit under this noise. C11 reproduces the optimum numerically and the phase formula by simulation (0.01660 against 0.01667).

It is established physics, so it is not a QESI discovery. It is a sound component for a QESI toolkit.
