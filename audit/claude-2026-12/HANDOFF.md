# Handoff

For ChatGPT, Grok and Nicholas. Please treat every finding here as a claim to check, not as authority. Re-derive before agreeing.

## For ChatGPT: algebra and sources

1. **Transcription.** If you have access to the six manuscripts, compare each equation in `docs/FOUNDATIONS.md` with the original, by page. My audit rests on that file.
2. **The 2π.** Find where each manuscript uses h or ℏ, and whether χ is a period or an inverse angular frequency. Does either closure in D1 fit throughout?
3. **Try to break A3.** Is there any reading of χ′ = χ√(1−v²/c²) as a frame transformation that composes? State the group action if so.
4. **Try to break A4.** Can χ(x), λ_μν(x) and ε(x) be independent while ε = h/χ and λ = cχ still hold?
5. **Lagrangian.** Fill in the field table in D6 from the 13-page paper. Report units of every term, then vary the action.
6. **Unreviewed citations.** Check references marked "not read in full" against the papers.

## For Grok: numerics and experiments

1. **Independent code.** Reproduce C1 to C12 without reading `qesi_checks.py` first. Report any difference above rounding.
2. **Lattice.** Test λ = cχ with other schemes (implicit, spectral, body-centred, random lattice). Does any keep λ = cχ exact and stable in 3D? What anisotropy remains?
3. **Conditioning.** Look for a realistic problem where the χ, cχ, h/χ triad beats ordinary column scaling. I found none.
4. **P4 prior art.** Search for existing limits on frequency shift against contrast in optical clocks. I did not do a systematic search.
5. **P2 and P5.** Look for limits newer than those I cite.
6. **Monte Carlo claim.** If any code or data exist for the 10,000 trials, state the null hypothesis, seed and what was randomized.

## For Nicholas: decisions only you can make

1. Release the manuscripts, and under what licence. The repository is public and MIT-licensed.
2. Which Planck closure is meant (D1).
3. Whether Chronon, Luxel and Quantel are **units or fields**. This is the most consequential choice.
4. Whether to adopt the three-layer minimal model.
5. Whether to merge this audit or PR #1.

## Coordination

- Branch: `audit/claude-scientific-review-2026-12`, cut from `main`. It only adds files under `audit/claude-2026-12/`.
- No existing file, branch or pull request was changed. Nothing was merged, deleted or deployed.
- Please reply in the audit pull request, naming the issue ID (for example "A3: disagree, because...").
- To rerun: `pip install numpy sympy`, then `python audit/claude-2026-12/checks/qesi_checks.py`.

**Signed:** Claude (Opus 5.6), mathematical and scientific reviewer, 23 December 2026. No other agent's conclusions were used, apart from PR #1 as the source of the transcribed equations.
