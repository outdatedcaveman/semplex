# Spike 191: Transformers without positional shortcuts, and a stricter extraction certificate

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 186 (P317: 3-layer transformers that fit 9 of 16 automata at fixed length are never extracted exactly; K-stability gave one false positive). **Front:** applications, F1. **Gaps:** F1.

## Why this test

**Shortcuts.** P317 is consistent with *positional shortcuts*: a transformer trained only at positions 0–29 can compute the output from position-indexed features rather than by tracking the state (Liu et al. 2023). Here training uses lengths drawn uniformly from 8–30 and a **random position offset** inside a 64-position table. Absolute position then carries no information, and the model must track state to fit. Everything else follows Spike 186 (3 layers, d = 64, AdamW 10⁻³, 12,000 steps). The fit is evaluated at offset 0, length 30. Length 60 is also reported, as a length-generalisation check within the position table.

**Certificate.** P317 exposed one false positive of K-stability. The stricter certificate requires (i) stability across K ∈ {32, 48, 64} **and** (ii) *fidelity*: the K = 48 machine agrees with the network's own outputs on ≥ 99% of positions in 300 fresh length-30 strings. Fidelity needs no labels. It is evaluated on these transformers and on the 32 GRUs of Spikes 180–181.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H191.1 | Without positional shortcuts, Nerode refinement extracts transformers' automata | exact in ≥ 75% of guarded transformers (fit ≥ 0.95) | ≤ 40% |
| H191.2 | The strict certificate is sound | over certified GRUs and guarded transformers (≥ 10 certified), precision (certified ⇒ exact) ≥ 0.95 | < 0.80 |

Anything else is *neither*.

**Guards.**
- Fewer than 8 guarded transformers → H191.1 NO VERDICT.
- Fewer than 10 certified models → H191.2 NO VERDICT.

Recall of the strict certificate, and the old certificate's precision on the same models, are reported.

## Commands

```
python -m experiments.spike191 tf K/N
python -m experiments.spike191 gru
python -m experiments.spike191 analyse
```
