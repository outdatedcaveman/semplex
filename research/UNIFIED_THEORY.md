# One law, many dictionaries: a unified theory of what training selects

**Status:** CONJECTURE, first two tests supportive (2026-12-10). Spike 210 (P340, MLP circuits at n = 4) and Spike 211 (P341, GRU Nerode states, sharpening with training time): Spike 212 (P342, geometric face): 4 of 4 held. Spike 214 (P344, regime): 2 of 3 held, 1 NEITHER at the bar. In total, across Spikes 210–212 and 214, 11 of 14 hypotheses held, 3 came out NEITHER and none broke. Spike 217 (P346): 3 of 3 held. The energy is the exact path norm. Spike 218 (P348): 3 of 3 held. Spike 221 (P351): one β ≈ 3.3 across Adam/GD, widths 4–64, tanh/ReLU (3 held, 1 neither); the kernel term returns with laziness and width. The law is prospective at n = 6 with β frozen from n = 4 (refit within 2%). Two follow-ups broke: an application derived from the law (a model selector, Spike 213), in a way the law itself accounts for; and a proposed *derivation* of β (unit recruitment, Spike 215). The law stands; that explanation of its sharpness does not. This note states the unification, maps every established result onto it by claim ID, and names the tests that could refute it. Spike 210 is the first test. Until a test is in, nothing here is stronger than the claims it cites.

## 1. The question

Across the programme, many methods "work":
- the reduced flow;
- the consensus of minimum circuits;
- the minimum ℓ₁ path norm;
- the kernel in the lazy regime;
- Nerode refinement and certified extraction;
- the "fewer meanings" completion in GRUs.

Several others fail:
- the kernel in the rich regime;
- exact minimisation (Nerode distillation);
- transformers under extraction;
- the Occam pull under label noise.

A unified theory has to say **why each one works where it works and fails where it fails**, from one statement.

## 2. The law

> **Selection law.** A trained learner L completes unseen inputs by sampling a function f consistent with what it fitted, with probability
>
>   P_L(f | S) ∝ Σ_{d ∈ D_L : d realises f, d fits S} exp(−β_L · C_L(d))
>
> where:
> - D_L is the learner's **dictionary**: the units of description its parameterisation makes cheap;
> - C_L(d) is the cost of description d in that dictionary;
> - β_L ≥ 0 sets how sharply cheaper descriptions win.

Three things vary between learners and regimes, and nothing else:

| Ingredient | What fixes it | Examples |
|---|---|---|
| **Dictionary D_L** | Architecture and regime: what a small parameter change can create | Threshold/ReLU hyperplanes (rich MLP); RKHS functions of the initial kernel (lazy MLP); Nerode states (recurrent nets); positional features (small transformers) |
| **Cost C_L** | The geometry the optimiser descends in (P291: the flow is steepest descent in a block norm) | ℓ₁ path norm = minimal ℓ₂ weight cost on the rescaling orbit (P296); circuit size as its discrete shadow; RKHS norm (lazy); number of states |
| **Sharpness β_L** | Training time and noise: how far the dynamics has gone from the initial kernel toward the minimum | Low early (frequency, kernel), high late (minimum cost) |

The sum over d is a **volume** term. A function with more cheap descriptions is more likely. This is the Ω factor of THEORY §3.8, and it is what makes the law *graded* rather than an argmin.

## 2a. Revision after Spike 217 (P346)

For MLPs the cost is identified: **C_L = the exact ℓ₁ path norm in the learner's own activation dictionary.** P(f) ∝ exp(−β·PN(f)) fits held-out completions at −1.12 nats/run, against −2.18 for circuit size plus kernel distance. Once the path norm is included, circuit size and kernel distance carry no weight. So the "two terms" of Spikes 210 and 214 (Occam and kernel) were two proxies for one energy:
- circuit size approximates the path norm from the discrete side;
- kernel distance approximates it near initialisation.

## 3. Every established result as a special case

| Result | Claim | How it follows |
|---|---|---|
| Nets complete toward minimum circuits (Occam pull) | P128, P262 (87% minimum-cost at n = 4) | Rich MLP dictionary = hyperplanes, C = circuit size, β large |
| Seed share ≈ circuit share (consensus law) | P321, A4 | β → ∞ restricted to minimum cost: P(f) ∝ number of minimum-cost descriptions of f, i.e. the volume term alone |
| Selection among mechanisms ∝ volume^γ × information tilt | THEORY §3.8, Spikes 19–20 | The same sum, read at the level of circuits instead of functions |
| The reduced flow predicts nets at the seed ceiling | P255–P257, P292, P316, P324, P328 | The flow is the *dynamic* that samples this law: steepest descent in the block norm tends to maximum margin in the dual (ℓ₁ path) norm (`research/FLOW_PATH_NORM_DERIVATION.md`, P291) |
| Minimum ℓ₁ path norm matches nets 76% (ceiling) | P282, P286 | The β = ∞ argmin of the right cost without the volume sum. It misses the graded part, hence the ceiling |
| Lazy nets are their linearisation; the kernel wins there | P269, P276 | Same law, different dictionary: lazy D_L = RKHS of the initial tangent kernel, C = RKHS norm (min-norm interpolation) |
| Kernel first, Occam later; frequency before meanings | P247, P334 | β grows with training time: early samples follow the low-β (smooth, frequency) end, late ones the minimum |
| GRUs complete toward fewer meanings, against majority and truth | P313 | Recurrent dictionary = states, C = number of Nerode classes |
| Deep-Nerode distinctions merge in geometry; naive clustering fails | P303, P304, P307 | The *representation* prices a distinction by the contraction needed to keep it. Expensive (deep) distinctions are compressed first |
| Nerode refinement extracts the machine exactly, with a certificate | P307, P308, P322 | Extraction reads the *behaviour*, i.e. the selected description in the state dictionary, not the geometry |
| Transformers do not extract as small automata | P317 | Their cheap dictionary is positional, so the minimal description of the data in *their* dictionary is not a small automaton |
| Exact Nerode minimisation hurts; teacher-merging loses to distillation | P312, P318, P323 | Forcing β = ∞ discards the volume term, which carries real information (the law is soft) |
| Label noise breaks the pull | A8, P154 | When no cheap description fits, the sum is dominated by fit/cost trade-offs; the law then predicts "one level simpler plus exceptions" (C20′) |
| Real data: pull on Wine, kernel wins elsewhere | A2, P258 | Dictionary mismatch: where the target is not cheap in hyperplane cost, the rich dictionary has no advantage over the kernel's |
| Units shared across seeds carry the computation | P319 | Shared units are the high-volume terms of the sum: descriptions that many runs find |

## 4. What is new (the law predicts things no single result does)

1. **Graded, not argmin.** For one function class, nets' completion frequencies should follow exp(−β·cost) × volume with a **single β**. It should not follow a uniform distribution over minimum-cost completions (consensus law) or an argmin (path-norm LP). *Spike 210 tests this.*
2. **Kernel and Occam are one energy.** Adding the lazy dictionary's term (distance from the kernel completion) to the rich one should improve prediction even in the rich regime, because β is finite and the kernel is where the dynamics starts. *Spike 210 tests this.*
3. **β is universal within a regime** and grows with training time. It should fall with laziness (α) and with label noise.
4. **Representation price = selection price.** The mean width of a meaning's hidden-state hull (`research/EUCLIDEAN_SPECTRUM_NOTE.md`) should be smaller for expensive (deep-Nerode) distinctions. This is the geometric face of the same cost. *Spike 211, with the extraction certificate.*
5. **Training improvement must be soft.** A theory-derived step can only help if it raises β gently *in the learner's own dictionary* (e.g. a flow-ordered curriculum or early stopping by flow agreement), not by forcing an argmin. This is the design rule for F2.

## 5. What would refute it

- β fitted on one half of tasks fails to predict the other half better than the consensus law (H210.1 broken).
- β differs between cost-3 and cost-4 tasks by more than 25% (H210.3 broken). The sharpness would then be task-specific, not a property of the learner.
- In a regime where the dictionary is known, the volume term adds nothing (completions are argmins). The law would then reduce to the path-norm LP, which is already capped at 76%.

## 6. What it does not yet do

- It is **not derived**: no theorem says gradient descent samples this distribution. The flow-to-max-margin argument (FLOW_PATH_NORM_DERIVATION) gives the β → ∞ limit under a heuristic step. The finite-β (Langevin-like) part is exactly the residual that Spikes 203–209 could not attribute to any deterministic factor (P335–P339). Spike 185's nets train full batch, so sampling noise is ruled out as the source. The remaining candidates are finite width and joint readout dynamics.
- The dictionary of a transformer is named, not measured.
- Relation to prior work: this is the description-length / Gibbs-posterior view of learning (Solomonoff, Rissanen; PAC-Bayes; the "simplicity bias" literature; Valle-Pérez et al. 2019). The new parts are:
  - the dictionary is the learner's own, fixed by its optimisation geometry (P291, P296);
  - the law is quantitative and prospective in this programme (P316, P324, P328);
  - one form covers MLP circuits, kernels and recurrent state machines.
