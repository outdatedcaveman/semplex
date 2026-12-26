# Spike 136: Is the mechanism activation-specific? Cross-activation prediction by the reduced model

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–135 (P255–P258: the reduced residual local-correlation flow predicts tanh nets at the seed ceiling). **Gaps:** A3 (mechanism of the Occam pull), A9. **Source prompt:** Teney et al., arXiv 2611.03756 (activation choice changes the inductive bias; `charter/LITERATURE_REVIEW.md`, 2026-12-04).

## Why this test

In the reduced model the activation enters in two places:
- the features the readout sees, σ(w·x+b);
- the locality window σ′(w·x+b) of the residual correlation that moves each unit.

If the reduced model *is* the mechanism, it must track the activation. Run with σ, it should predict nets trained with σ better than the same model run with another activation σ̃. So far every test of the model used tanh nets with a tanh model (Spikes 132–135). Nothing yet rules out a generic "any residual-correlation flow predicts any net" reading. This spike tests that prospectively on a second activation.

## Design

- **Tasks.** All Spike 36 n = 6 tasks with a minimum circuit (`occam_n6.json` cost not None), 64 inputs, 48 seen.
- **Nets (existing, not retrained).**
  - `spike36_raw/nets_n6_tanh.json`: tanh, width 8, 10 seeds.
  - `spike36_raw/nets_n6_relu.json`: ReLU, width 8, 10 seeds.
  - Both come from the same Spike 36 recipe; only fitted nets count.
- **Reduced model (Spike 132, unchanged except σ).**
  - Width 8, 5 model seeds per task, 300 steps, η = 0.05, norm-preserving unit updates.
  - The readout is refit by batched-Newton logistic regression every 10 steps.
  - σ ∈ {tanh, ReLU}. For ReLU, H = max(pre, 0) and σ′ = 1[pre > 0].
  - Seed 13,600 for both activations (the same initial weights).
- **Ceiling, per net activation:** as in Spike 133. Each of the first 5 fitted nets is compared against the majority of 5 others. Tasks need ≥ 6 fitted nets.
- **Measures, per net activation a ∈ {tanh, relu} and model activation s ∈ {tanh, relu}.**
  - `agree[a][s]`: mean over tasks of the agreement between the fitted a-nets and the majority of the fitted s-model seeds, on held-out inputs.
  - `ceiling[a]`.
  - `cross_net`: mean over tasks of the agreement between the majority of tanh nets and the majority of ReLU nets on held-out inputs. This sets how much room there is for discrimination.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H136.1 | The mechanism is activation-specific: the matched model predicts better | `agree[a][a] − agree[a][ã]` ≥ +0.01 for **both** a | ≤ 0 for **both** a |
| H136.2 | The reduced model reaches the ReLU seed ceiling (generality across activations) | `agree[relu][relu] / ceiling[relu]` ≥ 0.98 | ≤ 0.93 |
| H136.3 | The model reproduces the *difference* between activations | the sign of `agree[tanh][s]−agree[relu][s]` is not what counts; instead: the model majorities differ across activations at least half as often as the net majorities do (`1 − cross_model` ≥ 0.5·(1 − `cross_net`)) | `1 − cross_model` ≤ 0.2·(1 − `cross_net`) |

Here `cross_model` is the agreement between the tanh-model majority and the ReLU-model majority on held-out inputs. Anything else is *neither*.

**Guards.**
- If `1 − cross_net` < 0.03 (tanh and ReLU nets almost never differ), H136.1 and H136.3 get NO VERDICT: there is nothing to discriminate.
- A model activation whose fit rate is below 0.8 is reported. H136.2 is then judged on fitted seeds only, and the fit rate is reported alongside.

**Pre-stated reading.**
- **H136.1 and H136.2 held:** the flow is a mechanism, not a generic smoother. It moves with the activation the way the nets do. P255–P258 extend to ReLU.
- **H136.2 held, H136.1 broken:** the model predicts nets of either activation, but not *because* of σ′. The locality that matters (Spike 133, P256) would be generic, not activation-shaped.
- **H136.2 broken:** the reduced model is tanh-specific. The mechanism claim must then be bounded to smooth activations, or the ReLU model needs a different locality (its σ′ is a hard window).

## Commands

```
python -m experiments.spike136 run
python -m experiments.spike136 analyse
```

## Results

`experiments/results/spike136.json`; raw model outputs in `spike136_raw/`. 300 tasks; both model activations fit every seed (fit rate 1.0).

| nets \ model | tanh model | ReLU model | seed ceiling | matched − mismatched |
|---|---|---|---|---|
| tanh nets | **0.942** | 0.911 | 0.942 | +0.031 |
| ReLU nets | 0.910 | **0.934** | 0.930 | +0.024 |

- Majorities of tanh and ReLU nets differ on 6.7% of held-out cells (`cross_net` 0.933); the two model majorities differ on 7.7% (`cross_model` 0.923).
- Matched model over ceiling: tanh 1.000, ReLU 1.004.

### Verdicts

- **H136.1 HELD.** The matched model wins for both net activations: +0.031 for tanh nets, +0.024 for ReLU nets (bar +0.01 for both). The discrimination guard passes (net majorities differ on 6.7% of cells ≥ 3%).
- **H136.2 HELD.** The ReLU reduced model reaches 100.4% of the ReLU seed ceiling (bar 98%).
- **H136.3 HELD.** The models differ across activations on 7.7% of cells, against 6.7% for the nets (bar: at least half).

**Exploratory (not pre-registered).** On the 323 held-out cells where the tanh-net and ReLU-net majorities disagree, both models side with their own activation's nets on 59.4% of cells. Both side with the other activation on 5.3%. So the model reproduces *where* the activations differ, not just how often.

### What this means

- The reduced flow is activation-specific in the way trained nets are. Run with σ′ of tanh it predicts tanh nets; run with the hard ReLU window it predicts ReLU nets. Each sits at its own seed ceiling, and the cross-predictions lose 2.4–3.1 points.
- This rules out the generic reading of P255–P258 ("any residual-correlation flow predicts any net"). The locality window σ′ is the part that carries the activation's inductive bias. This is the mechanism-level form of Teney et al.'s finding that the activation choice shapes what is learned.
- **Limits.** Width 8, n = 6, two layers. Only two activations were tested; the nets are Spike 36's (AdamW, wd 0.03).
