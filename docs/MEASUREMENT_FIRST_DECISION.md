# QESI research decision — measurement first
Date: 2026-12-23
Status: Author-approved research direction; proposed integration, not merged.

## Track A: operational metrology (active)
Chronon χ_ref=1/f_ref, Luxel λ_ref=cχ_ref and Quantel ε_ref=h/χ_ref are **reference units/measurement quantities**, not independently dynamical physical fields. c and h are exact SI defining constants. f_ref must be declared; no physical accuracy or new-physics claim follows from changing units. Preserve h versus ℏ and angular-frequency versus ordinary-frequency conventions explicitly.

Build a frame-aware, uncertainty-aware measurement record with SI round trips, reference frequency, proper-time/worldline metadata, clock protocol, coherence as measured metadata, covariance and provenance. Environment may affect measured clock behavior through established physics; it does not redefine SI constants or units.

## Track B: 22-field theory (preserved, separate, unvalidated)
Preserve the May 2025 historical 22-field proposal, its original symbols, and its Lagrangian without silent edits. Its χ(x), λ_μν(x), ε(x) are *historical hypothetical fields*, not the operational units of Track A. No dynamics or empirical claims are adopted absent explicit action, tensor types, degrees of freedom, observables and comparisons with GR/QFT. Any proposed scalar-tensor or coherence coupling is a new test hypothesis, not a result derived from QESI.

## Review reconciliation
- PR #1: source index, historical claims and roadmap; original six manuscripts are not yet in the repo.
- PR #2 (Claude): algebraic audit, observer/boost critique, minimal measurement record, proposed benchmark; numerical scripts are not physical evidence.
- PR #3 (Grok): executable SI unit baseline and h/ℏ normalization checks; five reported tests are not a claim of improved accuracy.
- Shared finding: χ, cχ and h/χ depend on one chosen reference frequency; Planck t_P with h/t_P gives 2π E_P.
- Open work: audit actual manuscript Lagrangian, reproduce checks independently, settle historical conventions, validate reference values and implement the benchmark.

## Research controls
No merge or deployment without Nicholas's approval. Keep original manuscripts in an author-controlled private archive until explicit publication and licensing decisions. Archive negative/null results. All claimed improvements must be measured against an equivalent conventional SI/GR workflow under a preregistered protocol. Do not use QESI as a substitute for established navigation or timing software.
