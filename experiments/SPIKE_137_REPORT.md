# Spike 137: Does the reduced mechanism hold for wide nets? Width 32 and 128

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–136 (P255–P259: at width 8 the reduced residual local-correlation flow predicts trained nets at the seed ceiling, for tanh and ReLU, n = 6 and 8, and on real data). **Gap:** A3. Its stated next action includes "test the reduced model prospectively at … width 32".

## Why this test

Every test of the reduced model so far used width 8, close to the minimum circuit's width (2–3 units). Wider nets have many more units than the circuit needs. Two outcomes are possible:
- The flow is still the account: many units move by their residual correlation, and the readout combines them.
- Width brings in a different regime, closer to the kernel (Spike 36 found Occam agreement varies with width), and the reduced model, which has no shared optimiser, loses track.

This spike tests the unchanged model prospectively at two larger widths.

## Design

- **Tasks.** All Spike 36 n = 6 tasks with a minimum circuit (300 tasks), 48 of 64 inputs seen.
- **Nets (new).** `spike36.train` unchanged: tanh, AdamW lr 0.03, wd 0.03, 3,000 steps, out-scale 0.5. The only change is width m ∈ {32, 128}. 10 seeds per task; seed 13,700 + m.
- **Reduced model.** Spike 132's model, unchanged except width M = m (same as the nets). 5 model seeds, 300 steps, η = 0.05, readout refit every 10 steps by batched Newton with λ = 1e-3. Seed 13,750 + m.
- **Measures, per width.**
  - `agree_model`: agreement of each fitted net with the majority of fitted model seeds, on held-out inputs.
  - `ceiling`: each of the first 5 fitted nets against the majority of 5 others (Spike 133). Tasks need ≥ 6 fitted nets.
  - `agree_occam`: agreement with the circuit majority (Spike 132's predictor).
  - `agree_kernel`: agreement with `spike36.ntk(6, "tanh")`.
  - Fit rates of nets and model.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H137.1 | The mechanism holds at width 32 | `agree_model / ceiling` ≥ 0.98 at m = 32 | ≤ 0.93 |
| H137.2 | The mechanism holds at width 128 | `agree_model / ceiling` ≥ 0.98 at m = 128 | ≤ 0.93 |
| H137.3 | The mechanism stays ahead of the circuit majority as width grows | `agree_model − agree_occam` ≥ +0.01 at **both** widths | ≤ 0 at either width |

Anything else is *neither*.

**Guard.** A width where fewer than 90% of nets or of model seeds fit is reported, and its H137.1/2 verdict uses fitted seeds only.

**Pre-stated reading.**
- **H137.1 and H137.2 held:** the account is not tied to near-minimal width. The flow describes wide two-layer nets too, and A3's remaining work is depth and a derivation.
- **Held at 32, broken at 128:** the account holds where units are scarce. At large width another regime (lazy or kernel-like collective motion) enters, and the theory must say where the boundary lies.
- **H137.1 broken:** the width-8 results depended on width being close to the circuit size.

## Commands

```
python -m experiments.spike137 nets
python -m experiments.spike137 model
python -m experiments.spike137 analyse
```

## Results

`experiments/results/spike137.json`; raw outputs in `spike137_raw/`. 300 tasks per width. Every net and every model seed fit (fit rate 1.0 at both widths).

| width | model | seed ceiling | model / ceiling | circuit majority | kernel |
|---|---|---|---|---|---|
| 8 (Spike 133, for reference) | 0.943 | 0.942 | 1.000 | 0.903 | 0.799 |
| 32 | 0.959 | 0.962 | **0.997** | 0.910 | 0.804 |
| 128 | 0.963 | 0.967 | **0.995** | 0.911 | 0.808 |

### Verdicts

- **H137.1 HELD.** At width 32 the reduced model reaches 99.7% of the seed ceiling (bar 98%).
- **H137.2 HELD.** At width 128 it reaches 99.5% (bar 98%).
- **H137.3 HELD.** It stays ahead of the circuit majority by +0.049 (width 32) and +0.052 (width 128), against a bar of +0.01 at both.

### What this means

- The account is not tied to near-minimal width. With 4× and 16× more units than the width-8 tests, and 10–60× more than the minimum circuit, the unchanged flow still predicts trained nets at the seed ceiling.
- Wider nets agree with each other more (the ceiling rises from 0.942 to 0.967), and the model rises with them. The kernel rises only slightly (0.799 → 0.808), so width does not move these nets toward the kernel in this recipe.
- A3's remaining work is depth and a derivation.
- **Limits.**
  - Standard parameterisation with out-scale 0.5 and AdamW; no μP or lazy-scaled readout, which is where a kernel regime would be expected.
  - n = 6, two layers, tanh.
