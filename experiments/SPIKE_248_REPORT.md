# Spike 248: Predicting mechanism reuse in advance: the edit cost on top of the pretrained function

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 243 and 246 (P371, P375). Pretraining on a donor A steers held-out completions towards A's labels, from 96% (k = 1 conflicting cell) down to 78% (k = 6). There it was described with a hand-made Hamming reuse term fitted after the fact.

**Theory:** `research/MARGIN_FLOW_THEORY.md`. Starting from the pretrained parameters θ_A, the margin flow pays for the change, not for what already exists. The energy of a completion g is therefore the edit cost: the minimum ℓ₁ path norm of a correction network that, added to the pretrained net's real-valued output f_A, computes g:

  E_A(g) = min ‖a‖_cost  s.t.  y_g(x)·(f_A(x) + Φ(x)a + b) ≥ 1 for all 16 inputs.

This is the same LP as Spike 155/217, with an offset. With f_A = 0 it reduces to the ordinary path norm. No term is fitted to the reuse effect.

## Design

- **Nets.** Spike 246's settings for k ∈ {2, 6}. The pretraining phase is re-run deterministically (same seeds, so identical to Spike 246's pretrained nets) to record each net's f_A on the 16 inputs. The first 5 of the 10 seeds per task are used: 100 tasks × 5 seeds × 2 k values.
- **Dictionary.** Spike 155's tanh dictionary with 1,000 directions × 4 scales (4,000 atoms).
- **Costs per net and candidate (16 candidates):** E_A(g) and the plain path norm E_0(g), both from the same dictionary.
- **Laws.** One count per net; held-out ll per run on an even/odd task split (ridge λ = 1 on z-scored features, Spike 232's fitter):
  - L_E: E_A;
  - L_PN: E_0;
  - L_PN+Ham: E_0 and Ham(g, g_A), the descriptive law of P371;
  - uniform.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H248.1 | The edit cost captures reuse | ll(L_E) − ll(L_PN) ≥ 0.50 nats/run, pooled over both k | < 0.10 |
| H248.2 | One parameter, no hand-made term, matches the descriptive law | ll(L_E) ≥ ll(L_PN+Ham) − 0.10 | ll(L_E) < ll(L_PN+Ham) − 0.50 |
| H248.3 | The edit-cost law reproduces the dose-response | Its predicted mean agreement with g_A on held cells is within 0.05 of the observed agreement at both k | Off by > 0.15 at either k |

Anything between the bounds is NEITHER.
