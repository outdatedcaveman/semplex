# Spike 361: code prior vs network prior

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 352 (P536: the network's initialisation prior predicts trained completions best, −1.806 nats/run) and Spike 353 (P537); Proposal A of `research/NEXT_DIRECTIONS.md`, prompted by Weng's "Beating Neural Nets with Code" and Tegmark's MLISP (arXiv:2611.31775).

**Front switch** (AGENTS rule 6). Spikes 352–358 measured the network prior and the dynamics. This spike asks whether a *description-length* prior, a prior over programs, explains the same completions.

## Question

Two readings of the simplicity in trained nets' completions compete:
- **weight volume:** the network prior;
- **program length:** a code prior, as in Solomonoff and MDL.

They can be separated on the exact n = 4 atlas, because the code prior can be computed exactly.

## Design

- **Code prior.** A random formula from the grammar E → xᵢ (prob q, i uniform) | ¬E | E∧E | E∨E (each (1−q)/3). Its distribution over truth tables is the fixed point P = q·L + (1−q)/3·(¬P + P∧P + P∨P).
  - It is computed exactly by iteration. ∧- and ∨-convolutions of truth tables are pointwise products under superset and subset zeta transforms.
  - Primary q = 0.5; q = 0.45 and 0.6 are reported, not tested.
  - Each program of length ℓ has probability ∝ (choices)^{−ℓ}, so this is a 2^{−length}-type, Solomonoff-style prior summed over all programs.
- **Network prior.** Spike 352's (2·10⁷ initialisation samples, add-one smoothing).
- **Data.** Spike 348's rows: Spike 139's nets, 200 tasks, 16 completions each.
- **Measures.**
  - Plug-in log-likelihood per net run, with nothing fitted.
  - Held-out (even/odd folds) log-linear fits: TV (log P_net, −C, −K, −nv; P537), and TV + log P_code.
- **Check before registration.**
  - The fixed point converges (mass 1 − 5·10⁻¹⁴).
  - Every one of the 65,536 functions has positive code-prior mass.
  - The zeta-transform ∧-convolution matches brute force to 1.1·10⁻¹³.
  - P(x₁) = 0.143 and P(x₁∧x₂) = 0.0089.

## Hypotheses

**Validity condition, fixed now.** H361.1 and H361.3 are informative only if corr(log P_code, −C) over the 3200 completions is ≤ 0.95. Otherwise they are reported as NEITHER.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H361.1 | Nets' simplicity is weight volume, not program length | plug-in ll(network prior) − ll(code prior, q = 0.5) ≥ 0.05 | ≤ 0 |
| H361.2 | The two simplicity measures broadly agree | plug-in ll(code prior) − ll(uniform) ≥ 0.3 | ≤ 0 |
| H361.3 | Program length carries information beyond the network prior | held-out ll(TV + log P_code) − ll(TV) ≥ 0.02 | ≤ 0.005 |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
