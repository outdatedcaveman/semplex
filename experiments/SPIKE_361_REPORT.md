# Spike 361: code prior vs network prior

**Date:** 2026-12-30 · **Status:** answered (HELD ×1, BROKEN ×2) · **Follows:** Spike 352 (P536: the network's initialisation prior predicts trained completions best, −1.806 nats/run) and Spike 353 (P537); Proposal A of `research/NEXT_DIRECTIONS.md`, prompted by Weng's "Beating Neural Nets with Code" and Tegmark's MLISP (arXiv:2611.31775).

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

Run on 2026-12-30, from the commit pre-registering this report (285ccca). Results file: `experiments/results/spike361.json`; the code priors (q = 0.5, 0.45, 0.6) are in `experiments/results/spike361_code_prior.npy`.

**Plug-in log-likelihood per net run (nats), nothing fitted:**

| network prior | code prior q = 0.5 | q = 0.45 | q = 0.6 | uniform |
|---|---|---|---|---|
| **-1.806** | -3.081 | -2.944 | -3.404 | -2.773 |

**Held-out log-likelihood (fitted):**

| tempered network prior | tempered code prior | TV (P537) | TV + log P_code |
|---|---|---|---|
| -1.760 | -2.290 | -1.660 | -1.659 |

corr(log P_code, −C) over completions = 0.283, so the validity condition is met.

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H361.1 | **HELD** | network − code = **+1.275** | ≥ 0.05 |
| H361.2 | **BROKEN** | code − uniform = -0.309 | broken: ≤ 0 |
| H361.3 | **BROKEN** | (TV + code) − TV = +0.0016 | broken: ≤ 0.005 |

## What this means

- **Trained nets' simplicity is weight volume, not formula length.** The network's own prior predicts their completions 1.28 nats/run better than a Solomonoff-style prior over And/Or/Not formulas.
- **The code prior is wrong in shape, not empty.**
  - Used as is, it is worse than uniform. It concentrates on completions that short formulas compute but nets do not choose.
  - Tempered (one fitted exponent), it reaches −2.29, as good as the fitted cost-only law (Spike 210: −2.33). So it carries simplicity information, though its correlation with threshold cost is low (0.28).
  - That information is already contained in the network-prior law: it adds +0.002 nats/run.
- **For the description-length view (Weng; Tegmark).** On this exact atlas, the learner's inductive bias is not the shortest-program bias of a natural formula language. Programs and networks are different dictionaries, and the network's own dictionary wins.
  - This does not contradict code beating nets on tasks (Weng). That concerns what can be expressed and searched, not what a trained net prefers.
- **Limitations.**
  - One grammar, And/Or/Not over 4 leaves, with three q values. An MLISP-style language or threshold-gate formulas could behave differently.
  - n = 4, one learner family.

