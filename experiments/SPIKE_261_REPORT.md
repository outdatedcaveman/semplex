# Spike 261: Is the transformer law simply the random-init prior conditioned on the data? (early commitment; Mingard-style)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P385–P387: layer norm and sharpness are not the mechanism, and transformer β does not anneal, so the law is fixed early.
- Bhattamishra et al. 2023: random transformers are already biased towards low sensitivity.
- Mingard et al. (2006.15191): SGD samples functions roughly in proportion to their volume under the init prior.

## Design

- **Prior.** Sample N = 4·10⁶ random transformers from Spike 228's init distribution (architecture and init scales exactly as in training; torch seed 26_100). Record the function each computes, sign(output) on the 16 inputs, and tally counts over all 2¹⁶ functions.
- **MLP prior.** The same for Spike 224's width-32 tanh MLP init (N = 4·10⁶, numpy seed 26_101), using the uncentred output sign.
- **Prior law (no fitted parameters).** For each task, P(g) ∝ count(g) + 0.5 over its 16 candidate completions.
- **Data:**
  - Transformers: Spike 228 (100 tasks × 5 seeds).
  - MLPs: Spike 139's nets on the same tasks.
- **Score:** held-out ll per run. The prior law has nothing to fit; the cost laws use Spike 210's even/odd split.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H261.1 | The transformer law is its random-init prior conditioned on the data | ll(prior_TF) ≥ ll(L_TV) on transformer completions | ll(prior_TF) ≤ ll(L_TV) − 0.30 |
| H261.2 | Training reshapes the MLP law but not the transformer's | ll(L_PN) − ll(prior_MLP) ≥ 0.30 on MLP completions | ≤ 0 |

Anything between the bounds is NEITHER.

**Reported, without a verdict:** prior coverage (the share of candidates with nonzero count).
