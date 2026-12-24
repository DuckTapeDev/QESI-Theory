# QESI validation and falsification roadmap

## Evidence labels
- **Established**: standard SI definitions, dimensional analysis, and tested relativity/quantum theory.
- **Derived within a stated model**: mathematically follows from explicit assumptions, not necessarily experimentally confirmed.
- **Hypothesis**: a QESI-specific claim awaiting derivation and testing.
- **Historical claim, unverified**: a manuscript assertion without independently supplied evidence.

## Immediate mathematical checks
1. Write an unambiguous notation table separating base units χ, λ, ε from scalar/tensor fields χ(x), λμν(x), ε(x).
2. Fix h versus ℏ normalization; define the chosen reference photon and frequency operationally.
3. Confirm units of every Lagrangian term and coupling; specify signature, indices, boundary conditions, and gauge/diffeomorphism symmetries.
4. Derive Euler–Lagrange equations and stress-energy conservation; check covariance and well-posedness.
5. Explicitly recover standard special-relativistic clock comparison, Schwarzschild gravitational redshift, and conventional SI conversion as baseline cases.
6. Treat observer effects as physical detector/system couplings with stated measurement protocols; avoid assuming consciousness is required.

## Computational validation
- Implement deterministic unit-conversion tests using exact c and h.
- Reproduce published baseline predictions before adding QESI corrections.
- Log initial conditions, units, numerical solver, seed, tolerances, error estimates, and versions.
- Test convergence under spatial/temporal refinement and coordinate changes.
- Compare predictions against held-out measurements and uncertainty budgets.
- Preserve null results and record conditions that would falsify each added coupling.

## Proposed experiments (not established QESI successes)
- Optical/atomic clock comparisons across gravitational potentials.
- Interferometry with controlled coherence and gravitational effects.
- Decoherence experiments that isolate environment and detector response.
- Casimir geometry experiments with known electromagnetic/material effects as baselines.

## Open issues requiring resolution
- Historical manuscripts claim 10,000 Monte Carlo trials but do not provide the underlying data/code in the supplied materials. Do not label these independently validated.
- A few drafts contain placeholders and inconsistent energy values.
- Perceptual bandwidth and faster-than-light interpretations conflict with standard no-signaling expectations unless a precise testable mechanism is developed.
- Any new accuracy claim requires a numerical error budget and comparison against a clearly identified baseline.

## Release criteria
Do not claim QESI experimentally verified or a superior standard until reproducible calculations, uncertainty estimates, and independent measurements support those specific claims.
