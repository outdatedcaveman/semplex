# Spike 379: can an automaton be read out of a transformer when it is one a transformer can learn?

**Date:** 2027-01-02 · **Status:** pre-registered · **Follows:** Spikes 180, 181, 186, 191, 216 (P307, P308, P317, P322, P347). **Gap:** F1. **Front switch** (AGENTS rule 6) from U1.

P317 and P347 found that transformers which fit an automaton never yield it exactly (0 of 9, 0 of 7), and we read that as a fact about transformers. Yang et al. (COLM 2026, arXiv:2608.13433) prove which regular languages lie in C-RASP, the class on which transformers generalise to longer inputs: R-trivial ⊊ regular C-RASP ⊊ R^ω ⊊ aperiodic. An audit made before this registration (`research/checks/f1_class_audit.py`, criterion in `cerp/monoid.py`) finds that **all 16 automata of Spikes 184, 186 and 216 are outside R^ω, hence outside C-RASP** (15 are not even aperiodic). Our earlier tests contained no case where success was to be expected.

**Searches (AGENTS rule 9).** Knowledge graph on transformer inductive bias, RASP and symbolic extraction (coverage 0.41, low); library references on RASP. Read for this spike: Yang et al. §1–5 and Q&A; Huang et al. (ICML 2026, arXiv:2602.08857) §1–2 and results on failure, by search. Huang et al. already show that length-generalising transformers can be decompiled to RASP programs and others mostly cannot, **so the in/out contrast is their finding in another formalism.** What is tested here is narrower: whether our state-based extraction and its label-free certificate (built for recurrent nets) work on transformers inside the class. Not tested: machines that are in C-RASP but not R-trivial (bounded Dyck), and pretrained models.

**Our own claims on this.** P307/P308: extraction exact in 27 of 32 GRUs. P322: stability plus ≥ 99 % fidelity had precision 1.00 over 24 certified models.

## Design

- **Automata.** 30 random minimal Moore machines, two real letters plus a neutral one (which keeps the last token from giving the state away), binary output, five with 4 states and five with 5 in each group: `in` (R-trivial, so provably in C-RASP), `out_aperiodic` (aperiodic, violates R^ω), `out_periodic`.
- **Strings.** Each string has its own rate of real letters, log-uniform on [1.5/T, 0.6].
- **Models.** 3 layers, d 64, no positional encoding, BOS token; AdamW, 8,000 steps, length curriculum 8 → 30. One seed per automaton.
- **Accuracy** is averaged over true states, so a constant answer scores near 0.5. **Fit guard:** ≥ 0.98 at length 30. A group comparison needs ≥ 6 fitted models on each side (the two `out` groups pooled).
- **Extraction** exactly as in Spike 184/186 (k-means on hidden states, successors by letter substitution, Moore minimisation; K = 48). **Certificate** as in P322.
- **Baseline, reported only:** behavioural extraction from output queries alone (an L*-style table with all suffixes up to length 3). It is exact on all 30 true machines.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H379.1 | Inside the class, the machine can be read from hidden states | exact in ≥ 75 % of fitted `in` models | ≤ 40 % |
| H379.2 | The class, not the architecture, decided our earlier failures | exact rate `in` − `out` ≥ 0.40 | ≤ 0 |
| H379.3 | The class also decides length generalisation here | median accuracy at length 120: `in` ≥ 0.95 and ≥ 0.10 above `out` | difference ≤ 0 |
| H379.4 | The label-free certificate is sound on transformers | every certified model exact (≥ 6 certified) | precision < 0.90 |

Anything else is NEITHER; a missed guard gives NO VERDICT.

## Results

(to be filled after the run)
