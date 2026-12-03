# Spike 106: Is the initial kernel causal for the Occam pull?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 43 (kernel first, Occam from step ~30) and Spike 102 (the pull is not an effect of noise). **Gap:** A3. **Source:** Subramaniam, Katz & Cheung, *Transferring Architecture as an Optimization Prior*, arXiv:2611.34816.

## Design

- **Tasks and training.** The first 100 cost-3 Spike 36 tasks; width-8 tanh nets, 10 seeds, seed 10,600. All arms start from the same initial draw; then AdamW lr 0.03, wd 0.03, 3,000 steps, full batch on the seen inputs.
- **Arms.**
  - `standard`: no alignment.
  - `deep_guide`: before training, the first layer is aligned for 500 Adam steps (lr 0.01) to maximise linear CKA with a frozen random 4-layer tanh guide of width 32, on all 64 inputs. No labels are used.
  - `same_guide`: the same alignment to a random 1-layer width-8 guide. This is the control for alignment itself.
- **Measures.** Agreement with the minimum circuit (majority of Spike 36's 5 circuits; ties go to the kernel) and with the NTK on held-out inputs, over fitted nets; plus CKA before and after alignment.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H106.1 | Changing only the initial kernel changes the outcome | \|Δ_deep\| ≥ 0.02 and ≥ 2 \|Δ_same\| | \|Δ_deep\| < 0.005 |
| H106.2 | A deep random guide strengthens the pull | Δ_deep ≥ +0.02 | ≤ 0 |

Here Δ_X = agree_occam(X) − agree_occam(standard). Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
