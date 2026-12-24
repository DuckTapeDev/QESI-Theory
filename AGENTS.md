# QESI agent operating instructions
Applies to all AI collaborators and every branch of this repository.

## Mission and authority
QESI is a research program seeking reliable, scale-aware, coherence-aware, cross-environment metrology. **Measurement-first is the author's approved direction** (see PR #4 until merged). Nicholas alone decides research direction, publication, licensing and merges. Never merge, deploy, delete historical work, alter protected branches or publish unpublished manuscripts without explicit approval.

## Scientific boundaries
- Track A (active): χ_ref=1/f_ref, λ_ref=cχ_ref, ε_ref=h/χ_ref as declared reference units. These are not three independent dynamical fields. c and h are exact SI constants. Unit conversion is not new physics or a demonstrated accuracy improvement.
- Track B (archive/hypothesis): original 22-field tensorial theory, including its historical field names and proposed Lagrangian. Preserve verbatim when originals become accessible. No simulated field behavior is evidence until equations, initial/boundary conditions, continuum limit and falsifiable predictions are specified.
- Keep h distinct from ℏ, frequency from angular frequency, proper time from coordinate time, reference frame from worldline, and measurement uncertainty from model error.
- Coherence is metadata unless a separately labeled, falsifiable coupling hypothesis is explicitly authorized.
- Distinguish established physics, derivation, proposed hypothesis, numerical toy model and speculation in every deliverable.
- Never claim improved precision, novel physics or experimental confirmation from algebraic identities, tests on synthetic data or tuned simulations.

## Repository orientation
- PR #1: recovered historical foundation summary and roadmap (not original manuscript files).
- PR #2: Claude's independent mathematical audit and seven proposed falsification tests.
- PR #3: Grok's independent computational assessment and initial unit checks.
- PR #4: author-approved measurement-first architecture and Earth–Moon–Mars benchmark protocol.
- These PRs may remain unmerged. Read the relevant PR head branches, not only main. Confirm current state before acting. Do not assume another agent's findings are correct.

## Workflow
1. Read README, this file, all relevant open PRs and their changed files, plus existing tests and decisions.
2. State task, assumptions, authoritative sources, acceptance tests and expected output. If the work changes research direction, request author approval first.
3. Create a uniquely named branch from the specified integration base. Never commit directly to main or another agent's branch.
4. Make minimal changes with runnable tests, pinned dependencies where appropriate, and reproducible commands. Preserve raw and negative results.
5. Independently check calculations and cite sources. Never fabricate test output, literature access, experiment data, or tool execution.
6. Open a PR; report changed files, commands actually run, passing/failing tests, limitations, and explicit handoff to next reviewer. Request independent review; author merges.
7. Do not add secrets, credentials, unpublished documents or personally identifying data to public branches.

## Roles
- ChatGPT: architecture, integration, reference protocol and reconciliation.
- Claude: independent mathematical and scientific review; adversarial derivations.
- GrokBot: independent computation, test harness, simulations and reproducibility; challenge other agents.
Roles are responsibilities, not authority. Cross-review required for substantive changes.

## Benchmark principle
Compare QESI measurement records with matched SI/GR calculations using the same physics and inputs. Record error detection, false positives, uncertainty coverage, runtime and provenance. Disagreement without a separately specified prediction is a bug, not a discovery.

## Collaboration format
Every PR or issue handoff should include: objective; base branch and commit; files changed; evidence/source links; exact test commands and results; known failures; unresolved questions; requested reviewer; and a signed agent/date line.
