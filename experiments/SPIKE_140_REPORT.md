# Spike 140: Does the mechanism extend to depth 3?

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–137 (P255–P261, two layers only). **Gaps:** A3 (its "beyond two layers" item), A7.

## Why this test

The reduced flow was stated for one hidden layer. With two hidden layers, the inner units have no direct readout weight. The natural extension moves every hidden unit by its own σ′-weighted correlation with the residual it receives:
- the top layer receives the residual through its readout sign;
- the inner layer receives it backpropagated through the top layer.

Each unit's step is normalised, so its weight norm stays fixed. As before there is no optimiser state, no weight decay and no co-trained readout: the readout is refit by exact logistic regression.

This could fail: an inner layer moved this way might not settle where AdamW-trained deep nets settle. A *top-only* control freezes the inner layer at its initialisation. It asks whether the inner layer's flow matters at all.

## Design

- **Tasks.** All Spike 36 n = 6 tasks with a minimum circuit (300), 48 of 64 inputs seen.
- **Nets (new).**
  - Three-layer tanh, widths 8–8, N(0, 0.5²) weights and biases, readout N(0, 0.5²).
  - AdamW lr 0.03, wd 0.03, 3,000 full-batch steps on the mean logistic loss over seen inputs (the Spike 36 recipe).
  - 10 seeds per task, seed 14,000.
- **Reduced flow (depth 3).**
  - Same initialisation scheme, 5 seeds, seed 14,050.
  - 300 steps, η = 0.05, readout refit every 10 steps (batched Newton, λ = 1e-3).
  - Residual r = (y − p) on seen inputs.
  - Top unit k: c_k = sign(a_k) Σ r σ′₂ₖ [h₁; 1].
  - Inner unit j: e_j(x) = Σ_k a_k σ′₂ₖ(x) V_kj, and c_j = Σ r e_j σ′₁ⱼ [x; 1].
  - Each unit's weight vector moves by η · c/‖c‖ · ‖w₀‖.
  - **Top-only control:** the inner layer is frozen at initialisation, everything else the same.
- **Measures.**
  - `agree_full` and `agree_top`: agreement of fitted nets with the flow's majority on held-out inputs.
  - `ceiling`: Spike 133's leave-one-out majority-of-5.
  - `agree_occam`: the circuit majority, as in Spike 132.
  - Fit rates.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H140.1 | The layer-wise flow accounts for depth-3 nets | `agree_full / ceiling` ≥ 0.98 | ≤ 0.93 |
| H140.2 | The inner layer's flow matters | `agree_full − agree_top` ≥ +0.02 | ≤ 0 |
| H140.3 | The mechanism still beats the circuit majority at depth 3 | `agree_full − agree_occam` ≥ +0.01 | ≤ 0 |

Anything else is *neither*. **Guard:** a flow variant with fit below 0.9 is judged on fitted seeds only, and its fit rate is reported.

**Pre-stated reading.**
- **All held:** the mechanism is layer-wise. Each layer follows the local correlation with the residual it receives, and the account is not specific to one hidden layer.
- **H140.1 held, H140.2 broken:** depth-3 nets on these tasks act like two-layer nets on random inner features. The inner layer's learning is not what selects the completion.
- **H140.1 broken:** the two-layer mechanism does not compose. Depth needs its own account (A7).

## Commands

```
python -m experiments.spike140 run
python -m experiments.spike140 analyse
```

## Results

`experiments/results/spike140.json`; raw outputs in `spike140_raw/`. 300 tasks; nets fit 1.0, full flow 1.0, top-only flow 0.993.

| predictor | agreement with depth-3 nets |
|---|---|
| seed ceiling | 0.945 |
| layer-wise flow (full) | **0.936** (0.991 of ceiling) |
| circuit majority | 0.899 |
| top-only flow (inner layer frozen) | 0.849 |
| kernel (two-layer NTK) | 0.816 |

### Verdicts

- **H140.1 HELD.** The layer-wise flow predicts depth-3 nets at 99.1% of the seed ceiling (bar 98%).
- **H140.2 HELD.** Freezing the inner layer costs 0.087 (bar +0.02). The inner layer's own flow matters.
- **H140.3 HELD.** The flow beats the circuit majority by +0.037 (bar +0.01).

### What this means

- **The mechanism is layer-wise.** Each layer moves by the σ′-weighted correlation with the residual it receives: directly for the top layer, backpropagated for the inner one. Run that way, the flow accounts for three-layer nets as it does for two-layer nets. The two-layer account composes.
- **The inner layer is not a random feature map.** With it frozen, the prediction falls below the circuit majority (0.849).
- **Limits.**
  - With per-unit normalisation and an exact readout, the layer-wise flow is close to normalised gradient descent. What it removes is Adam, weight decay and the co-trained readout. So this shows that those three are not needed for the selection; it does not isolate a new principle beyond "local residual correlation, layer by layer".
  - Two-unit threshold targets, which two layers already represent. Targets that need depth (gap A7) remain untested.
