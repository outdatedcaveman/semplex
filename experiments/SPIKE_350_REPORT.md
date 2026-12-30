# Spike 350: is the essential-variable razor present in every training regime?

**Date:** 2026-12-30 · **Status:** answered (NEITHER ×1, HELD ×2) · **Follows:** Spike 348 (P529: beyond cost and kernel, nets avoid completions with more essential variables, at θ_nv ≈ 3 nats per variable); Spikes 214 (P344, laziness) and 215 (P345, width).

## Question

Spike 348 found a third term in the unified selection law, from one set of nets (Spike 139's). The law claims that its parameters are properties of the learner. So:
- the razor term should be present in every regime;
- its weight should move with the regime in an interpretable way.

**Laziness.** Spike 214 showed that laziness moves weight from cost to kernel: β falls from 1.86 to 1.49 as α goes 1 → 30. If the essential-variable razor is a rich-regime effect, like the cost term, θ_nv should fall with α too. This is the registered direction. The kernel completion may already encode part of it, which would make the fall clean.

**Width.** Spike 215 found β nearly constant in width. If the razor is a property of the learner family, θ_nv should be width-stable too.

The GRU dictionary of Spike 211 has no essential-variable analogue (each choice is one output bit of an automaton), so it is not used.

## Design

- **Data.** No new training.
  - Spike 214's runs at α ∈ {1, 3, 10, 30}.
  - Spike 215's raw runs at widths 4, 16 and 32. Widths 8 and 64 have no raw run file on disk, so they are not used.
  - All are on Spike 139's 200 tasks at n = 4, with 16 completions each. Checked before registration: 1992–2000 fitted net runs per regime.
- **Features.**
  - C: the atlas cost;
  - K: the kernel distance;
  - nv: the number of essential variables of the completion, from the ANF as in Spike 348.
- **Models.** M4 (−C, −K) and V (−C, −K, −nv), fitted by exact Newton (`cerp/loglin.py`).
  - Gain: the held-out log-likelihood difference V − M4, with even/odd task folds as in Spikes 210 and 348.
  - θ_nv: fitted on all tasks.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H350.1 | The razor term is present in every regime | gain ≥ 0.02 nats/run in all 7 regimes | gain ≤ 0.005 in ≥ 2 regimes |
| H350.2 | Laziness weakens the razor | Spearman ρ(α, θ_nv) ≤ −0.8 | ρ ≥ 0 |
| H350.3 | Width does not change it | max/min of θ_nv over the 3 widths ≤ 1.25 | > 1.5 |

Outcomes between the bounds are NEITHER.

## Results

Analysed on 2026-12-30, from the commit pre-registering this report (39b64b2). Results file: `experiments/results/spike350.json`.

| regime | gain V − M4 (nats/run) | β | κ | θ_nv |
|---|---|---|---|---|
| α = 1 | 0.0436 | 1.83 | 1.17 | 2.32 |
| α = 3 | 0.0080 | 1.74 | 1.53 | 1.09 |
| α = 10 | 0.0054 | 1.43 | 1.57 | 0.98 |
| α = 30 | 0.0044 | 1.47 | 1.53 | 0.83 |
| width = 4 | 0.0724 | 1.65 | 0.73 | 2.66 |
| width = 16 | 0.0507 | 1.72 | 0.98 | 2.49 |
| width = 32 | 0.0423 | 1.75 | 1.18 | 2.30 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H350.1 | **NEITHER** | gain ≥ 0.02 at α = 1 and at every width (0.042–0.072). At α = 3, 10, 30 it is 0.0080, 0.0054, 0.0044: one regime ≤ 0.005 | held: all ≥ 0.02; broken: ≥ 2 regimes ≤ 0.005 |
| H350.2 | **HELD** | ρ(α, θ_nv) = -1.00; θ_nv 2.32 → 1.09 → 0.98 → 0.83 | ≤ −0.8 |
| H350.3 | **HELD** | max/min θ_nv over widths = 1.158 | ≤ 1.25 |

## What this means

- **The essential-variable razor is a rich-regime term.**
  - In the rich regime (α = 1, every width) it adds 0.04–0.07 nats/run, with θ_nv ≈ 2.3–2.7 nats per variable. This reproduces Spike 348's ~3 on independent training runs.
  - Under laziness its weight falls monotonically, and from α = 3 on its held-out gain is below 0.01 nats/run.
  - What remains of it is absorbed by the kernel term: κ rises from 1.17 to 1.53 as α grows.
  - This is the pattern Spike 214 found for the cost term. Cost and razor are both features of feature learning, and the lazy kernel carries little of either.
- **H350.1 is NEITHER, not HELD.** The term is not present in every regime: it is present in the rich ones. The registered claim, "in every regime", was too strong.
- **Width.** θ_nv is stable within 16 % (2.67, 2.49, 2.30). It drifts slightly downward as κ rises (0.73 → 1.18), consistent with wider nets being lazier at fixed initialisation scale.
- **Consequence for the unified law.** The law's third term belongs with β, not with κ: P(f) ∝ exp(−β·C − θ_nv·nv − κ·K), where β and θ_nv both shrink under laziness.

