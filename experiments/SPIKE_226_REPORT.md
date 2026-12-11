# Spike 226: Does the selection law predict when representations transfer across architectures (Plato's Key)?

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 108 (P232): Plato's Key reproduces on the Boolean atlas;
- Spike 221 (P351): tanh and ReLU nets follow exp(−β·PN), each in its own dictionary (β 3.26 and 3.62).

**Theory:** `research/PATH_FORWARD_2026-12-11.md` §3, hypothesis C1. Two learners can share a key only where their laws agree. **Gaps:** U1, A11, F1.

## Design

- **Tasks.** Spike 139's 200 tasks at n = 4: 12 seen inputs, 4 held out.
- **Nets.** Spike 108's recipe ported to n = 4 (Adam, 3,000 steps, weight decay 0.03): tanh width 8 and ReLU width 32, 4 seeds each, seeds 22_600 (tanh) and 22_601 (ReLU). Only fitted nets are used.
- **Transfer.** For every tanh→ReLU and ReLU→tanh pair in a task: fit Spike 108's centred Procrustes map with global scale on the 12 seen inputs, feed the donor's rotated hidden key on the held-out inputs to the recipient's readout, and score transfer (the recipient outputs the donor's answer) on held-out inputs where the two disagree. The per-task transfer rate pools all pairs.
- **Law overlap** per task: OV = Σ_f min(P_tanh(f), P_relu(f)) over the 16 completions, with:
  - P_tanh ∝ exp(−3.2557·PN_tanh) (Spike 217's path norms);
  - P_relu ∝ exp(−3.617·PN_relu) (Spike 221's path norms);
  - both β frozen from P346 and P351.
- **Analysis.** Tasks with at least 3 disagreement inputs pooled across pairs.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H226.1 | Transfer succeeds where the two laws agree | Spearman ρ(OV, transfer rate) ≥ 0.30 over tasks | ρ ≤ 0 |
| H226.2 | The effect is substantive | transfer in the top OV tercile − transfer in the bottom tercile ≥ 0.10 | ≤ 0 |

Anything between the two bounds is NEITHER. If fewer than 30 tasks qualify, both are NO VERDICT.
