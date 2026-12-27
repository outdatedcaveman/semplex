# Spike 301: Theorem 7's −2 ln u rate for XOR, with roulette on relevant draws (follows Spike 300)

**Date:** 2026-12-27 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 300 (P481), Theorem 7 (P475).

## Question

Spike 300 showed Theorem 7's rate for AND (slope −0.94 ± 0.23 against −1), but its XOR estimates were heavy-tailed (slope −3.7 ± 1.3), and the XOR part was underpowered. The variance comes from the *relevant* draws: the conditional inert probability scales roughly like (m₁m₂)^u, where m_i are the two neurons' margins, so at large u a few draws dominate.

## Setup

- **Estimator.** Spike 300's adaptive importance sampler (`experiments/c/spike300_is.c`, frozen), extended in `experiments/c/spike301_xor.c` by Russian roulette.
  - A pilot of 20,000 passing relevant draws sets Q, the 99th percentile of m₁m₂.
  - Each passing relevant draw is then processed (K = 8 inert draws) with probability π = min(1, (m₁m₂/Q)^u) and weighted 1/π. This is unbiased.
  - XOR thresholds are drawn from U[−2, 2] with exact reweighting, as in Spike 300.
- **Range.** XOR only, u = 1…16. 10⁶ passing relevant draws per cell; two independent seeds per cell (A: 301000 + u, B: 302000 + u).
- **Disclosure.** Before registration, one timing test was run (seed 7, u = 3): ln P = −20.72, relative s.e. 0.10. Spike 297's direct estimate at u = 3 was −20.24, but Spike 297 did not record its clustering variance (64 inert draws per relevant draw), so it is not used as a reference here.
- **Script.** `python -m experiments.spike301 run [WORKERS]` → `experiments/results/spike301_raw/`; `python -m experiments.spike301 analyse` → `experiments/results/spike301.json`. D(u) and slopes use the inverse-variance-weighted combination of seeds A and B.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H301.0 | The estimator is reproducible: seeds A and B agree | \|ln P_A − ln P_B\| ≤ 3·s.e. (combined) in ≥ 90% of cells | ≤ 70% of cells |
| H301.1 | Theorem 7's rate for a two-neuron task | slope σ of D(u) on ln u over u = 9…16 within 0.5 of −2 | \|σ + 2\| ≥ 1.0 |
| H301.2 | XOR falls faster than AND, as w* = 2 versus 1 predicts | σ_XOR − σ_AND (AND from Spike 300: −0.94) ≤ −0.5 | ≥ 0 |

Between the bounds is NEITHER. The propagated s.e. of σ is reported; if it exceeds 0.5, H301.1 is reported as underpowered alongside its verdict.

**What a verdict means.**
- H301.1 held: Theorem 7's (u!)^{−w*} law is seen for both w* = 1 (Spike 300) and w* = 2.
- H301.1 broken with H301.0 held: a reproducible rate different from −2, against Theorem 7.

## Results

(none yet)
