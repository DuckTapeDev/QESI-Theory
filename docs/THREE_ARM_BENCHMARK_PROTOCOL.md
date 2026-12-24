# Three-arm operational QESI benchmark amendment
Status: proposal for independent review; supersedes the **two-arm comparison design** in PR #4 if adopted. No experiment has yet been run.

## Critical confound identified by Claude
Comparing bare SI with QESI plus metadata does not isolate the QESI triad's contribution. A positive result could be entirely due to metadata, validation or implementation quality.

## Matched arms
A. **SI-basic:** reference calculations in SI with the minimum required input contract.
B. **SI-plus-metadata:** same SI calculations and exactly the same metadata, typed validation, uncertainty ledger, provenance, review prompts and automated checks as C, but without χ/λ/ε conversions.
C. **QESI-plus-metadata:** identical calculations and metadata as B, with χ/λ/ε representation/conversions.

Use the same ephemerides, physics, clock models, numerical precision, interface affordances, runtime environment and test cases. Differences B vs C isolate the triad; A vs B estimate the metadata effect. Treat differences in physical predictions as errors absent a separately specified physical hypothesis.

## Blind error-injection
Predeclare broad error classes, not the exact hidden cases. An independent evaluator holds out random seeds, error details, transformations and scoring data from implementers. Split training and evaluation injections. Count correct detections, false alarms, time-to-diagnosis, numerical agreement, and uncertainty coverage; publish all outcomes and nulls. Never tune against held-out cases.

## Falsification/retirement criteria (to be approved before runs)
- If C offers no reproducible incremental benefit over B across predeclared metrics, do not claim the triad adds practical value; retain only as optional representation or retire it from the operational standard after author review.
- If C adds conversion mistakes, runtime or cognitive burden without a compensating benefit, recommend retiring it from Track A.
- If Track B cannot produce mathematically consistent, observationally distinct, bounded predictions after a specified research gate, recommend suspending active development while preserving historical archives.
No retrospective threshold changes. Nicholas sets final numerical thresholds and retirement decisions.

## Sources and verification
Prefer independently maintained standards, published timing conventions and reference libraries (e.g. ERFA/Astropy and NAIF SPICE) with pinned versions and documented limitations. A Python identity test is not experimental evidence. Track calibration vs held-out validation per v1.3.
