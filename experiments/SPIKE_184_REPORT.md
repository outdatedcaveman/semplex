# Spike 184: Certified automaton extraction from transformers

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 180–181 (P307, P308: Nerode refinement extracts the exact automaton from 27/32 GRUs, where geometric clustering gets 9/32, and K-stability certifies it without labels). **Front:** applications, F1 (interpretability). **Gaps:** F1.

## Why this test

Spikes 180–181 worked on recurrent nets, which have an explicit state update. Transformers have none. A causal transformer's representation of a prefix is its hidden state at the prefix's last position. Its "transition" under a letter x is the hidden state one position later, with x placed there. Causal attention makes that state depend only on the prefix plus x. Extraction by behaviour should carry over unchanged. If it does, the method is architecture-agnostic, which is what matters for interpretability practice.

## Design

- **Models.** One 2-layer causal transformer (Spike 60's `tf` build: d = 64, 4 heads, length 30) per automaton of Spike 87, 16 in all. Trained with Spike 109's recipe (Adam 0.003, 6,000 steps, batch 64, length 30, linear readout), seed 18,400 + id. Fit guard: accuracy ≥ 0.95 on fresh length-30 strings.
- **Points.**
  - 400 random strings of length 30 (seed 18,000 + id). Every position t ≤ 28 is a point, with hidden state h_t.
  - The successor under x is the hidden state at t + 1 when position t + 1 is set to x (one forward pass per t and x).
  - Each point's output is the sign of the network's own readout.
- **Start.** A virtual start cell whose x-successor is the majority cell of position-0 states with letter x.
- **Methods.** As in Spike 180:
  - R: K = 48 fine k-means, majority outputs and transitions, Moore minimisation.
  - B: silhouette-k clustering, k ≤ 12.
  - K-stability across K ∈ {32, 48, 64} (Spike 181).
- **Score.** *exact* means output-equivalence to the true automaton on all nonempty words.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H184.1 | Nerode refinement extracts transformers' automata | R exact in ≥ 75% of guarded models | ≤ 40% |
| H184.2 | …better than geometric clustering | R exact − B exact ≥ 4 models | ≤ 0 |
| H184.3 | K-stability certifies it | ≥ 90% of stable models are exact, with ≥ 6 stable | < 70% |

Anything else is *neither*. **Guard.** Fewer than 8 guarded models → NO VERDICT for all three.

**Pre-stated reading.**
- **Held:** certified behavioural extraction is architecture-agnostic. Transformers' positional code is absorbed by minimisation, which merges cells that differ only in position.
- **H184.1 broken:** a transformer's behaviour at length ≤ 30 is not well summarised by a small machine on its own states. For example, it may count positions rather than track the automaton state; the extracted machine size would then show this.

## Commands

```
python -m experiments.spike184 run
python -m experiments.spike184 analyse
```
