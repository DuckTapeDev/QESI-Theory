# QESI v1.3 locked requirements — research summary
**Author:** Nicholas B. Carter. **Original locked:** 2026-12-06. **This file:** a paraphrased navigation aid, not a replacement for the privately held normative original.

## Authority
The v1.3 original explicitly says it governs subsequent QESI theory, simulation, measurement, interpretation, publication and applications, supplementing earlier manuscripts. Earlier conflicting language is subordinate to its safeguards. It does NOT declare any unit, field, action or prediction experimentally established. Changes may strengthen or refine safeguards, not silently weaken them. The measurement-first decision of December 23 is compatible with this research discipline.

## Requirements to implement
1. **Measurand contract:** operational definition, measurement map, calibration/reference, units/normalization, environment/boundaries, space/time resolution, estimator, validity/failure domain, uncertainty, transformation law.
2. **Non-Earth-centric layers:** separate covariant or dimensionless mathematical core, local operational reference realizations and conventional output units. Explicitly declare gravitational metric/potential, temperature, pressure, acceleration, rotation, radiation, composition and boundaries as relevant; never smuggle Earth defaults into universal constants.
3. **Identifiability:** report the equivalence class of physical states indistinguishable at stated resolution/measurement map; distinguish uniquely inferred, gauge/coordinate/scale-equivalent and unresolved structure. Stable patterns are not automatically unique entities.
4. **Causality:** separate descriptive/predictive/causal claims. If different microscopic realizations of an apparent macro-intervention have different consequences, label the causal interpretation unresolved.
5. **Coherence:** distinguish physical coherence, statistical dependence, causal consistency, semantic consistency and agreement with prior assumptions. A possible structured signature depends on length scale, observation lag, frequency, interaction order and representation/coarse graining; do not reduce to an unexplained scalar.
6. **Scale invariance:** audit resolution, finite-size, translations/rotations, partitioning, sampling, regulators, direct versus recursive coarse-graining, gauge/coordinate/unit/representation changes, interaction order and temporal windows. Report an invariance *vector* and residual sensitivities, not a universal label after one test.
7. **Timescale-qualified levels:** justify any hierarchy with observation lag, spectral/dynamical evidence, validity window and failure threshold; do not equate information and thermodynamic entropy without assumptions and evidence.
8. **Uncertainty ledger:** distinguish measurement/calibration, sampling, numerical/discretization/finite-size, parameter, model-form, representation/coarse-graining and environmental uncertainties; propagate material covariance and common-mode effects.
9. **Calibration vs validation:** freeze model, code, parameters, measurement map and ontology rules; calibrate on designated data, evaluate on disjoint environments/scales/held-out data; publish residuals and failures; revalidate after changes. Re-fitting every environment is not universality.
10. **Adversarial nulls:** test shuffles/surrogates, spectrum-preserving controls, lower-order pairwise models, common-cause models, coordinate/gauge alternatives, alternate coarse-graining and synthetic known-truth systems.
11. **Numerical verification:** 64×64 is a test grid, not QESI's definition. Compare 32×32, 64×64, 128×128 and larger where practical; analytic Gaussian/harmonic controls, known propagators/conservation laws, critical/frustrated systems, Brownian/fractional Brownian, discrete/log-periodic scaling, causal non-uniqueness and coordinate/environment changes. Record seeds, solver and convergence.
12. **Evidence labels:** E = experimentally supported in a specified regime; D = derived under stated assumptions; N = numerically supported under stated tests; H = hypothesis/unconfirmed physical interpretation. Independently label interpretation descriptive, predictive, causal or unresolved. Do not promote evidence between regimes.

## Mandatory result record
Measurand; operational definition; reference/calibration; environment/boundaries; resolution/window; measurement/computational model; identifiable equivalence class; coherence signature; invariance audit; uncertainty ledger; null/alternative models; calibration data; held-out validation; known failures; evidence and interpretation status; version/reproducibility resources.

## Six-question release gate
Before a consequential claim: (1) defined/measurable? (2) covariant/invariant under relevant transformations? (3) identifiable and only up to what equivalence? (4) held-out prediction without refit? (5) alternative/null explanation excluded? (6) uncertainty, traceability, numerical error, assumptions and failure conditions quantified?

## Implementation priority
Integrate these as typed schema fields, validation checks and experiment report templates for Track A; reuse them as mandatory audit gates for Track B. This summary is not permission to publish the full original specification or manuscripts.
