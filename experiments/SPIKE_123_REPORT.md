# Spike 123: Is the Occam pull kernel adaptation at the exit from the lazy phase?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 122 (P246: the pull is function-first, at steps 30–100) and Spike 106 (P230: the *initial* kernel is not causal). **Gap:** A3 (E2 Explains).

## Mechanism under test

In the first few dozen steps the empirical neural tangent kernel (eNTK) changes: early feature learning. Kernel regression with this *adapted* kernel then selects the minimum-circuit completion. Prior art on kernel adaptation and alignment:
- Baratin et al. 2021 (implicit regularisation via neural feature alignment);
- Atanasov, Bordelon & Pehlevan 2022 ("silent alignment");
- Fort et al. 2020 (the eNTK changes fastest early, then stabilises).

If this holds, the pull is a property of *which kernel* the first steps produce, and the mechanism question becomes why that kernel favours small circuits.

## Design

- **Tasks.** Spike 103's 100 cost-3 tasks (n = 6), with Spike 36's circuit majority. Recipe as Spike 36 (tanh, width 8, AdamW), 10 seeds, seed 12,300.
- **(a) Adapted-kernel prediction.**
  - Parameters are recorded at steps 0, 10, 30, 60, 100, 200, 300, 1,000 and 3,000.
  - At each, the eNTK on all 64 inputs gives K_t = J Jᵀ, with J the logit Jacobian over all parameters.
  - `kpred(K_t)` (ridge on the seen labels, as Spike 36) predicts the held-out inputs.
  - Measured: agreement of that prediction with the circuit majority, and with the trained net's final outputs.
- **(b) Causal freeze.**
  - Training is re-run with the same initialisation, but the first layer is frozen after step t ∈ {0, 30, 100, 300}; only the readout keeps training.
  - pull = agreement with the circuit − agreement with the NTK, on fitted nets.
  - Recovery = pull(freeze at t) / pull(full training).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H123.1 | The adapted kernel predicts the trained net | agree(K_100 prediction, net) − agree(K_0 prediction, net) ≥ +0.05 | ≤ 0 |
| H123.2 | The adapted kernel carries the pull | agree(K_100 prediction, circuit) − agree(K_0 prediction, circuit) ≥ +0.05 | ≤ 0 |
| H123.3 | Adaptation happens at kernel exit | by step 100 the eNTK has made ≥ 90% of its total gain (step 0 → 3,000) in agreement with the net | ≤ 50% |
| H123.4 | Kernel-exit features suffice (causal) | freezing the first layer at step 100 recovers ≥ 80% of the full pull, and freezing at step 0 ≤ 20% | freezing at step 100 recovers ≤ 30% |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
