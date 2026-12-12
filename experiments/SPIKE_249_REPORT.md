# Spike 249: Normalised nets with a fixed output scale: is β set by the scale? (nGPT test of the margin mechanism)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P364, P368, P370: for GD, β is a single function of the attained margin. It is frozen by squared loss and capped by label smoothing.
- Loshchilov & Ginsburg, "Training nGPT" (2608.01284): normalised transformers constrain parameter norms.

**Prediction:**
- If β is made by margin growth, then a net whose weight norms are fixed, and whose output scale s is fixed, cannot grow its margin beyond what s allows.
- β should therefore freeze during training, at a level that rises with s.
- The GD margin curve of P370 should predict that level from the attained margin.

## Design

- **Network.** Width-32 tanh MLP on Spike 224's tasks (200 n = 4 tasks × 10 seeds). Each hidden unit's [w, b] is renormalised to norm 2 after every step; the output vector to unit norm; logit z = s·(w₂·tanh(W₁x + b₁)) − z₀.
- **Training.** Logistic loss, projected GD lr 0.3, init seed 24_900.
- **Arms:** s ∈ {2, 4, 8}.
- **Checkpoints:** t = 4,000 and 16,000.
- **Measured per checkpoint:** β (one-parameter path-norm law) and the median mean seen-cell margin m.
- **Prediction curve:** β = 1.146 + 1.072·ln m, frozen from P370.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H249.1 | A fixed scale freezes β | \|β(16k) − β(4k)\| ≤ 0.05 in every arm | > 0.15 in any arm |
| H249.2 | β rises with s | β(16k) strictly increasing in s | Any adjacent pair reversed by more than 0.05 |
| H249.3 | The GD margin curve predicts normalised nets | \|β_pred − β_obs\| / β_obs ≤ 0.10 for all three arms at 16k | > 0.25 in any arm |

Anything between the bounds is NEITHER.

**Guard:** an arm fitting fewer than 50% of runs at 16k is excluded. If fewer than two arms remain, every verdict is NO VERDICT.
