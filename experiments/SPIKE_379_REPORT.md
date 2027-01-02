# Spike 379: can an automaton be read out of a transformer when it is one a transformer can learn?

**Date:** 2027-01-02 · **Status:** answered (HELD ×2, NEITHER ×2) · **Follows:** Spikes 180, 181, 186, 191, 216 (P307, P308, P317, P322, P347). **Gap:** F1. **Front switch** (AGENTS rule 6) from U1.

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

Run from the pre-registration commit (1f80e44). `experiments/results/spike379.json`. 28 of 30 models pass the fit guard.

| group | fitted | exact from hidden states | certified | exact from outputs only | accuracy at 30 | 60 | 120 | 240 |
|---|---|---|---|---|---|---|---|---|
| in | 10/10 | 7/10 | 6 | 10/10 | 1.000 | 1.000 | 0.997 | 0.978 |
| out_aperiodic | 10/10 | 2/10 | 1 | 10/10 | 1.000 | 0.998 | 0.985 | 0.966 |
| out_periodic | 8/10 | 0/8 | 0 | 8/8 | 0.992 | 0.973 | 0.930 | 0.874 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H379.1 | **NEITHER** | 70 % exact | held ≥ 75 %; broken ≤ 40 % |
| H379.2 | **HELD** | 0.70 − 0.11 = 0.59 | ≥ 0.40 |
| H379.3 | **NEITHER** | 0.997 against 0.965, a gap of 0.031 | `in` ≥ 0.95 and gap ≥ 0.10 |
| H379.4 | **HELD** | 7 of 7 certified are exact | all exact, ≥ 6 certified |

## Post hoc (not verdicts; `research/checks/spike379_posthoc.py`)

- **The contrast is firm for the pooled groups and only suggestive within aperiodic machines.** In against all out: Fisher p = 0.003. In against out_aperiodic, where fit is equal: 7/10 against 2/10, p = 0.070. Periodic machines are also fitted less well, so part of the pooled gap may be fit quality.
- **A certified machine is the machine at training length only.** Model 3 is certified and exact, and falls to 0.69 accuracy at length 240. The certificate says what the network computes on strings like those tested, not that it will keep computing it.
- **Reading the hidden states added nothing here.** Querying outputs alone gave the exact machine in all 30 models, including the two below the fit guard. These machines have 4 or 5 states and can be identified from strings of a few letters, which every model gets right. The comparison could differ for larger machines; that is untested.

## What this means

- P317's reading is corrected: machines **can** be read exactly out of transformers' states, in 9 of 28 fitted models here against 0 of 16 before, and mostly when the machine is R-trivial.
- **The class boundary itself shows no length effect here.** In against out_aperiodic does not differ at length 120 or 240 (Mann–Whitney p = 0.85, 0.97); only the periodic machines fall behind (p = 0.004, 0.027), and they already fit less well at length 30. Yang et al. report a collapse outside the class. Our test differs: many of our long strings are diluted with neutral letters, we stop at 8 times the training length, and we train one recipe without their per-language model selection. This is not evidence against their theorem.
- The practical case for state-based extraction is weak until it beats output queries somewhere.
