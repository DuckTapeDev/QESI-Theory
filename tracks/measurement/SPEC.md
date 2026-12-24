# Track A — operational measurement specification (v0.1)
Status: active research; no accuracy advantage established. Approved parallel-track direction: 2026-12-23.

## Scope
Develop portable, reproducible measurement records and timing benchmarks without changing established physical laws. Define χ_ref=1/f_ref, λ_ref=cχ_ref and ε_ref=h/χ_ref for declared finite positive ordinary frequency f_ref. These are dependent reference quantities, NOT dynamical fields. Explicitly distinguish h/ℏ, proper/coordinate time, frames, worldlines and measurement models.

## Record contract
Every result includes measurand and operational definition, measurement map, reference/calibration chain, SI and optional QESI representation, environment/boundaries, spatial-temporal resolution, frame/worldline/time scale, uncertainty and covariance, coherence type/method/timescale/uncertainty (if used), validity/failure domain, provenance, identifiable equivalence class, invariance audit, held-out validation and evidence labels E/D/N/H.

## Three-arm benchmark
A: SI-basic. B: SI plus *all the same* metadata and validation as C. C: QESI triad plus identical metadata/validation. Hold physics, ephemerides, solver, input cases, precision and developer effort accounting constant. Compare B vs C to isolate triad contribution; A vs B isolates metadata. Blinded held-out error injections. Record detection, false alarms, uncertainty coverage, round-trip error, runtime and usability.

## Tests and milestones
A0: constants, conventions, SI/QESI roundtrips, rejection of invalid input, independent reference checks; tests are algebraic only.
A1: typed schema, covariance propagation, frame/time-scale validation and provenance; negative tests.
A2: Earth clock, Earth–Moon, Earth–Mars and deep-space scenarios with independently maintained ERFA/Astropy and SPICE references and published uncertainty budgets.
A3: pre-registered blinded three-arm evaluation and negative/null publication.
A4: independent human/AI review; retain, simplify or retire triad based on incremental B vs C value.
No numerical performance claim until measured.
