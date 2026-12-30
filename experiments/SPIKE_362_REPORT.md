# Spike 362: code priors with sharing and with threshold gates

**Date:** 2026-12-30 · **Status:** pre-registered · **Follows:** Spike 361 (P547). There, an And/Or/Not *formula* prior lost to the network prior by 1.28 nats/run and was worse than uniform. Its stated limitation was "One grammar … An MLISP-style language or threshold-gate formulas could behave differently". This spike tests both, closing Proposal A of `research/NEXT_DIRECTIONS.md`.

**Prior-art search (AGENTS rule 9).**
- Read: Tegmark's MLISP (arXiv:2611.31775) and Spike 361.
- Not yet read: Dingle, Camargo & Louis 2018 (an LZ-complexity simplicity bias for input–output maps), the nearest work on code-length priors versus learner priors.
- The shared mind's full-text search timed out during today's audit (`research/KNOWLEDGE_AUDIT_2026-12-30.md`).
- We do not claim novelty for "network prior beats code prior". The claim tested is about the exact n = 4 atlas.

## Question

Spike 361's formula prior cannot share subexpressions, so it counts formulas, not circuits. It also has no threshold primitive, while the nets and the atlas are threshold circuits. Two questions follow:
- Does a code prior with sharing (a stack language with DUP and SWAP, which computes circuits rather than formulas) come closer to the nets?
- Does a code prior with a threshold primitive (MAJ₃) come closer?

## Design

Both priors are estimated over all 2¹⁶ four-input truth tables, with the bit encoding of Spikes 139/348/361.

1. **Threshold-formula prior (TF).**
   - Grammar: E → xᵢ (prob q = 0.6, i uniform) | ¬E | E∧E | E∨E | MAJ(E, E, E) (each 0.1). The mean offspring is 0.8, so the grammar is subcritical.
   - Estimated by **population dynamics**: a pool of M = 2·10⁶ tables is repeatedly replaced by grammar draws whose children are taken from the pool, for 80 rounds. Then pool histograms are accumulated over 10 further rounds (2·10⁷ draws).
   - The fixed point of this map is the grammar's distribution.
2. **Stack-language prior (SL; MLISP-style, with sharing).**
   - Postfix programs over 9 tokens {x₁, x₂, x₃, x₄, NOT, AND, OR, DUP, SWAP}, drawn uniformly.
   - Program length L is geometric: stop after each token with probability 0.1, length cap 40.
   - A program is valid iff it never underflows the stack and ends with exactly one value; that value is its function.
   - P_SL(f) ∝ number of valid sampled programs computing f, from 4·10⁷ sampled programs.
   - DUP lets a subresult be reused, so short programs compute small circuits.
3. **Validation (measurement gate, fixed now).** The same population-dynamics code, run on Spike 361's grammar at q = 0.5, must reproduce Spike 361's exact prior to total-variation distance ≤ 0.02. If it does not, TF results are reported but H362.1 (TF part) and H362.3 are NEITHER.
4. **Smoothing.** Add-one on counts, as for Spike 352's network prior.
5. **Data and measures.** As in Spike 361:
   - Spike 348's rows (Spike 139's nets, 200 tasks × 16 completions) with Spike 352's network prior;
   - plug-in log-likelihood per net run;
   - held-out even/odd log-linear fits of TV (log P_net, −C, −K, −nv) and of TV + log P_code.

## Hypotheses

**Validity condition** (as in Spike 361). Hypotheses involving a code prior are informative only if corr(log P_code, −C) over the 3200 completions is ≤ 0.95 for that prior. Otherwise they are NEITHER.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H362.1 | The network prior beats both new code priors | plug-in ll(net) − max(ll(TF), ll(SL)) ≥ 0.05 | ≤ 0 |
| H362.2 | Sharing helps: circuits are closer to nets than formulas | plug-in ll(SL) − ll(Spike 361 formula prior, q = 0.5) ≥ 0.1 | ≤ 0 |
| H362.3 | A threshold primitive helps | plug-in ll(TF) − ll(Spike 361 formula prior, q = 0.5) ≥ 0.1 | ≤ 0 |
| H362.4 | Some code prior carries information beyond the network-prior law | max over TF, SL of held-out ll(TV + log P_code) − ll(TV) ≥ 0.02 | ≤ 0.005 |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
