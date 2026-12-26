# Spike 241: Scale-free representation costs for transformers (after P365)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 235 (P365). The final weight norm recovers the MLP energy (ρ 0.97 with PN), but carries no information for layer-normed transformers, whose norm is partly scale-free.

**Theory:** `research/MARGIN_FLOW_THEORY.md`. If the margin flow samples KKT points by how far, and how hard, the parameters must travel to reach them, costs measured along the path survive layer norm's rescaling.

## Design

- **Training:** Spike 235's transformer, tasks and candidates (100 tasks × 16 candidate completions g, trained on all 16 inputs labelled by g; one shared init per task, torch seed 23_500), **without weight decay**. Adam lr 3·10⁻³, 2,000 steps.
- **Two costs per candidate:**
  - **R_dist** = ‖θ_T − θ₀‖² at the end: the distance moved from init.
  - **R_time** = the first step at which all 16 labels are correct (2,001 if never).
- **Unfitted candidates:** R = 1.5 × the task's largest fitted value, as in Spike 235.
- **MLP calibration:** the same two costs for Spike 235's width-32 tanh MLP (Adam lr 10⁻², no weight decay).
- **Laws:** one-parameter exp(−β·R) per cost, with held-out ll per run on an even/odd split. They are fitted to Spike 228's transformer completions and Spike 139's MLP completions.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H241.1 | A scale-free path cost explains transformer completions better than hand-made smoothness | max(ll(R_dist), ll(R_time)) − ll(L_MS) ≥ 0.10 | max(…) ≤ ll(L_TV) |
| H241.2 | The path costs are architecture-specific | On transformer completions, the better transformer cost beats the same cost measured on MLPs by ≥ 0.10 | ≤ 0 |
| H241.3 | Calibration: the MLP path costs track the path norm | Spearman ρ(R_dist_MLP, PN) ≥ 0.7 | < 0.4 |

Anything between the bounds is NEITHER.
