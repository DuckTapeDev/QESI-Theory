# Earth–Moon–Mars timing benchmark — design v0.1
Status: protocol/design only. No benchmark run or demonstrated performance gain.

## Research question
Does a QESI-formatted operational measurement record reduce *detectable workflow errors* and improve traceability/uncertainty coverage relative to a conventional SI + relativistic-timing workflow, while reproducing the same physical predictions?

## Two arms
A. Plain SI + established relativistic clock/time-transfer calculations with explicit ephemerides, conventions and uncertainty.
B. The same underlying physical equations and input data, but represented by the QESI reference triad and metadata record (frame/worldline, reference frequency, coherence, covariance, provenance). Convert outputs back to SI.

A and B must share physical models, constants, ephemerides, integrators and numerical precision. Differences in physical output are bugs unless a separately preregistered, independently testable hypothesis is introduced.

## Cases
1. Earth surface clocks at different heights: weak-field gravitational redshift, proper time and uncertainty.
2. Earth-orbiting clock: orbital kinematic and gravitational contributions, including a GPS-style sanity check; do not assume GPS correction alone establishes a lunar or Martian result.
3. Earth–Moon: compare surface and orbital clocks and a specified Earth–Moon time-transfer link. Record body-centered frames, potential models, trajectories and light-time conventions.
4. Earth–Mars: compare surface clocks and an interplanetary transfer link across a declared epoch, with planetary motion and solar potential.
5. Deep-space reference clock: heliocentric trajectory and link comparison to Earth.
Each case requires a fixed epoch, coordinate timescale, reference frame, worldlines, potential/ephemeris model, signal path, and measurement uncertainty. Never substitute Earth gravity for lunar or Martian gravity.

## Preliminary algebraic gates (not physical validation)
- Exact c and h, χ=1/f, λ=cχ, ε=h/χ, invertible SI↔QESI conversion.
- At χ=t_P (defined with ℏ), ε/E_P=2π, not 1; distinguish period from inverse angular frequency.
- Dimensionless invariants unchanged across reference frequencies.
- Lorentz transformations compose correctly; elapsed proper time is not a frame-coordinate transformation.
- Round trips, uncertainty propagation and covariance sanity checks.

## Acceptance criteria to pre-register
1. Numerical agreement A vs B at declared tolerance justified by solver and uncertainty; no blanket 10^-18 target for all scenarios.
2. SI↔QESI↔SI round trip within tested floating-point tolerance.
3. Correct detection and explanation of deliberately injected mistakes: h/ℏ swap, wrong frame, proper vs coordinate time, wrong gravitational body, missing covariance/correlation, incorrect time scale.
4. Quantify detection rate, false alarms, developer effort and runtime for both arms under equivalent input validation; blind and randomize error injection where feasible.
5. Uncertainty coverage from synthetic truth and independent cross-checks; distinguish simulated data from observed measurements.
6. Every run saves configuration, seed, software versions, ephemeris version, raw outputs, failures and null results.

## Work packages
M0 — Independently reproduce Claude's algebra and Grok's five baseline tests; compare results, flag discrepancies.
M1 — Define typed measurement schema and SI conversion library with tests; do not introduce dynamical fields.
M2 — Establish authoritative reference calculations and documented clock/time-transfer protocols for Earth, Moon, Mars and deep space.
M3 — Implement matched baseline arms, error injection and quantitative scoring.
M4 — Independently review results, including null findings; only then decide whether QESI adds practical value.

## Collaboration handoff
ChatGPT: schema, benchmark protocol, integration and tests; compare source transcription when originals are accessible.
Claude: independent review of mathematical conventions, frame/time-scale definitions, uncertainty propagation and numerical tolerances.
Grok: independent baseline replication, simulation harness, seeded error injection and performance reporting.
Nicholas: publication/licensing, research direction and merges.

## Exclusions
No 22-field simulation, coherence-induced frequency correction or speculative beyond-c signaling is part of this benchmark. Any future deviation model must have a predeclared equation, predicted sign/size and falsification threshold.
