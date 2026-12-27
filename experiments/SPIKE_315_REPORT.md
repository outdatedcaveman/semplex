# Spike 315: does a peaked density (Laplace) prior stay factorial? The atom-versus-density dichotomy (leaps L2, L5)

**Date:** 2026-12-27 · **Status:** answered (NEITHER ×2) · **Follows:** Spike 309 (P491), Proposition 13.

## Question

Proposition 13 says an atom at zero in the inert prior makes the razor exponential (Spike 309: slopes of D on ln u near 0). Theorem 7's argument says any prior with a bounded density near 0 keeps the factorial law (slope ≈ −1 per needed unit), however peaked the density. A Laplace prior is the standard "sparsity" prior, and it has no atom. **Prediction:** it behaves like the uniform prior, not like spike-and-slab. Sparsity-promoting densities do *not* buy MDL scaling; only exact zeros do.

## Setup

- **Estimator.** `experiments/c/spike315_is.c` (copy of Spike 309's estimator with PRIOR = 2): each inert weight ~ Laplace(0, β = 0.5) truncated to [−1, 1] (density at 0 ≈ 1.16, against 0.5 for uniform). Sampled with Spike 300's uniform adaptive proposal, reweighted by Π 2ρ(b_k). Checks before registration: with β = 10⁶ it reproduces the uniform prior's estimate exactly (u = 4, same seed), and it is identical at u = 0.
- **Tasks / range.** AND and XOR, m = 2, u = 8…16, two seeds (A: 315000 + 100·task + u, B: 315500 + 100·task + u), 10⁵ passing relevant draws per cell.
- **Script.** `python -m experiments.spike315 run` / `analyse` → `experiments/results/spike315.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H315.1 | A density prior stays factorial | slope of D on ln u over u = 9…16: AND ≤ −0.6 and XOR ≤ −1.3 | AND ≥ −0.3 or XOR ≥ −0.6 (spike-and-slab-like) |
| H315.2 | Reproducibility | seeds agree within 3 combined s.e. in ≥ 90% of cells | ≤ 70% |

**What a verdict means.**
- H315.1 held: the razor's class is set by atom versus density, so Laplace/L1-type priors are on the factorial side.
- H315.1 broken: peaked densities already give MDL-like scaling at these u, and Proposition 13's dichotomy is only asymptotic.

## Results

Run 2026-12-27 (`experiments/results/spike315.json`), 36 cells, 10⁵ passing draws each.

**Measurement bug fixed before verdicts:** the analysis script, derived from Spike 309's, still referenced Spike 309's three verdict labels and crashed (NameError). It was relabelled to H315.1–2. No numbers changed.

| prior | AND: slope / mean D (u = 9…16) | XOR: slope / mean D |
|---|---|---|
| uniform (Spike 300) | −0.94 / −2.86 | −2.08 / −5.86 |
| **Laplace β = 0.5 (this spike)** | **−0.41 / −2.06** | **−1.40 / −4.09** |
| spike-and-slab q = ½ (Spike 309) | −0.05 / −0.63 | −0.15 / −1.23 |

| ID | Verdict | Measured |
|---|---|---|
| H315.1 | **NEITHER** | XOR slope −1.40 meets its bar (≤ −1.3), AND slope −0.41 falls between −0.6 and −0.3 |
| H315.2 | **NEITHER** | 16/18 cells agree across seeds (0.89; bar 0.90) |

**Reading.**
- The slopes are underpowered. Per-cell errors on ln P reach 0.34–0.66 at u ≥ 15, so a slope over u = 9…16 has an error of about ±0.5. The AND slope cannot separate −1 from −0.3.
- *Post-hoc observation (not a verdict), which separates the classes more clearly than the slopes:* the levels. Laplace's mean D lies 0.80 (AND) and 1.77 (XOR) above the uniform prior's. The factorial law predicts that a density prior only rescales the ℓ₁-volume, by the density ratio at 0 per needed unit: log(1.156 / 0.5) = 0.84 per unit, i.e. 0.84 and 1.68. Both measured shifts match within error. The spike-and-slab levels (−0.63, −1.23) are of a different kind: they sit near log q per unit, 1.4–2.3 nats above Laplace per unit.
- So the data are consistent with the dichotomy: a density, however peaked, rescales the factorial law, while an atom changes its form. The pre-registered slope test did not decide it. A decisive version needs about 4× lower per-cell error at u ≥ 14.
