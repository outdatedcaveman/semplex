# Spike 266: The soft Kan extension: does one temperature between counting and minimising beat both?

**Date:** 2026-12-16 · **Status:** pre-registered (this commit, before any computation of the soft masses) · **Follows:**
- `research/CATEGORICAL_FRAMEWORK.md` §8: counting (Codex's W, P393–P403) and minimising (path norm, P346) are the β = 0 and β → ∞ ends of one Kan extension in the semiring ([0, ∞), +, ×).
- Codex's spikes 121301 and 121302: 64 and 78 fresh four-bit table pairs; tanh and ReLU learners; held cell 0.

## The soft extension (no learner refits)

- **Gates.** Codex's census: 1,880 non-constant threshold gates. Each is realised by integer parameter vectors θ ∈ {−3, …, 3}⁵ under both tie conventions (z > 0 and z ≥ 0). Each realisation has cost ‖θ‖₁.
- **Soft gate weight:** s_β(g) = Σ over realisations θ of g of exp(−β·‖θ‖₁), plus one coverage ticket of cost 16. At β = 0 this equals Codex's tickets (raw multiplicity + 1).
- **Soft mass of a function f:** M_β(f) = Σ over distinct gate pairs (i < j) and o ∈ {AND, OR} with g_i o g_j = f of s_β(g_i)·s_β(g_j). This is Codex's W at β = 0; as β → ∞ it is dominated by the minimum total integer cost.
- **Prediction for table t:** p_β(t) = M_β(t + 1) / (M_β(t) + M_β(t + 1)), the probability of 1 at the held cell. For each pair, the predicted shift is p_β(b) − p_β(a), against the observed shift in Codex's frozen results, using Codex's eligibility rule (both tables, both arms, ≥ 16 fitted seeds).
- **β grid:** {0, 0.125, 0.25, 0.5, 1, 2, 4, 8}.
  - **Selection:** β*_arm minimises the mean absolute error on 121301's pairs.
  - **Test:** on 121302's pairs (held out).
  - **Endpoints:** β = 0 (counting) and β = 8 (near-tropical minimum).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H266.1 | An intermediate temperature beats both ends on held-out pairs | In both arms, MAE(β*) ≤ min(MAE(0), MAE(8)) − 0.005 on 121302 | In either arm, MAE(β*) > min(MAE(0), MAE(8)) |
| H266.2 | Tanh sits nearer counting than ReLU | β*_tanh < β*_relu | β*_tanh > β*_relu |

Anything between the bounds is NEITHER, including equal β* for H266.2.

**Reported, without a verdict:** the MAE of Codex's P (tanh-dictionary path cost) and Z (zero shift) on the same held-out pairs.
