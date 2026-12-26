# Path forward for the unified selection law (after the 24-source batch of 2026-12-11)

**Where the theory stands** (`research/UNIFIED_THEORY.md`, gap U1):
- **The law.** A trained learner completes unseen inputs by sampling P(f) ∝ exp(−β·PN(f)), where PN is the learner's own ℓ₁ path norm: a description length in its own dictionary.
- **Evidence for it:**
  - prospective from n = 4 to n = 6 with β frozen (P348);
  - one β ≈ 3.3 across Adam/GD, widths 4–64 and tanh/ReLU (P351);
  - log-linear in PN, not in the margin (P353);
  - the kernel term returns when training is lazy (P344, P351);
  - the same form holds for GRU state counts (P341) and in representation geometry (P342).
- **What is open:**
  1. why β ≈ 3.3 (recruitment, init measure and margin were refuted: P345, P352, P353);
  2. what a transformer's dictionary is (P317, P347);
  3. an F2 step that changes *what training samples* (P343);
  4. scale and real data.

Each source below is placed against one of these four. The depth of reading is recorded in `charter/LITERATURE_REVIEW.md` (2026-12-11, second batch).

## 1. Deriving β: training as an annealed Gibbs sampler (open problem 1)

- **Nitanda, *Slowly Annealed Langevin Dynamics* (JNNS 33:143, 2026).**
  - Annealed Langevin dynamics tracks a moving Gibbs target π_t ∝ exp(−ω(t)V − λ(t)‖·‖²/2) with KL guarantees, if the schedule is slow.
  - **Bearing.** Our sharpness *grows during training* (P341: the cost share rose from 0.18 to 0.52 over steps 10–300). It is constant across width and optimiser once training finishes (P351), and lower when training is lazy. That is the signature of an annealed Gibbs measure whose inverse temperature is set by *how far the dynamics has annealed*, not by the parameterisation.
  - **Hypothesis A1.** β(t) follows an annealing schedule in effective training time (the integrated learning rate times gradient norm), and saturates once the training loss is below the margin.
  - **Test.** Fit β at many checkpoints for GD and Adam. Collapse the curves onto one function of effective time, with a pre-registered criterion: the same shape across optimisers within 10%.
- **Zhou et al., *The hidden ratio in Adam* (arXiv 2609.35392).**
  - Adam in the tied-β regime is sign momentum modulated by a scale-stable ratio.
  - **Bearing.** Sign descent is steepest descent in ℓ∞, and its dual is ℓ₁. That is the geometry in which a path norm is the natural cost. It extends P291 (the flow is block steepest descent) to Adam itself, and fits the finding that Adam and GD share β only after convergence (P351).
  - **Use.** The derivation note gets a Step 2′: Adam's sign dynamics pick the ℓ₁ geometry directly.
- **Bu et al., universal scaling law (read 2026-12-11, first batch).** Trajectories are convex-like, which gives closed forms for how the loss and the norm evolve. Combined with A1, this predicts β(t) from the learning-rate schedule. **Test** as part of A1.

## 2. What a transformer's dictionary is (open problem 2)

- **Anato, Sakai & Imaizumi, *Softmax transformers adaptively learn heterogeneous functions* (arXiv 2612.17155).**
  - Softmax attention implements a *multiscale kernel estimator* that chooses bandwidths locally, which makes it minimax-optimal over Besov classes.
  - **Bearing.** This is a concrete candidate for the transformer's dictionary: **locally adaptive kernel smoothing, not states.** It explains P347 directly. With or without positional embeddings, the transformer's cheapest description of an automaton task is a local smoother over the input, not a small machine, so extraction fails.
  - **Hypothesis T1.** Transformer completions of unseen automaton inputs follow exp(−β·C_Besov), a local-smoothness cost over string space (e.g. variation across Hamming or edit neighbourhoods), better than exp(−β·#states).
  - **Test.** Reuse Spike 216's NoPE transformers and Spike 183-style hidden-state completions; compare the two costs held out.
- **Hayase, *Spectra of random and attention matrices* (JNNS 33:124).** A Gaussian-equivalence description of softmax attention at initialisation. **Use:** the lazy (kernel) end of the transformer law, i.e. the analogue of κ.
- **Park, Choe & Veitch, *The linear representation hypothesis* (arXiv 2311.03658).**
  - The right inner product for concept directions is a *causal* one, not the Euclidean one.
  - **Bearing.** The mean-width certificate (P342) uses Euclidean geometry, and it failed silently on transformers in the sense that it abstained on all of them. Re-measuring mean width under the causal inner product (the inverse covariance of the unembedding) is a cheap F1 refinement.

## 3. Convergence across learners is a consequence of the law (open problem 4, interpretability)

Several sources report that independently trained models share representations:
- **Aguilar, "Great minds think alike":** frozen LMs read linearly mapped audio, video, protein and other encoders.
- **TransLatent (arXiv 2612.09098):** one orthogonal frame for the residual streams of 20 LMs, recovering about 93% of next-token loss.
- **dnhkng, *Plato's Key without attention*:** RNN and SSM keys rotate into transformers at 59–74%, while transfer *into* RWKV is weak at 17–19%.

**What the law adds.** If two learners sample from exp(−β·C₁) and exp(−β·C₂), their representations can agree only where their dictionaries assign similar costs. The law therefore predicts *when* convergence holds:
- high transfer where the two costs agree;
- low transfer where one learner's cheapest description is unavailable to the other (positional transformers, and RWKV as a recipient).

Two findings already line up:
- **P298/P350:** prediction and recall objectives produce shared geometry. Aguilar finds that the latent-predictive V-JEPA 2 survives a rigid rotation far better than masked-pixel VideoMAE (81% vs 53%). That is the same effect at scale.
- **Our Plato's Key reproduction (Spikes 108–109, P232).** It has the data for a direct test.

- **Hypothesis C1.** Across task and learner pairs at n = 4, Procrustes transfer accuracy is predicted by the overlap of the two learners' law distributions (1 − total variation between exp(−β·PN₁) and exp(−β·PN₂)), with Spearman ρ ≥ 0.5.
- **Test.** Pre-register; use tanh vs ReLU nets (different dictionaries, same β; P351).

**Outcome (Spike 226, P355):** C1 is refuted. Transfer is high (0.84) but *anti*-correlated with law overlap (ρ = −0.25).

## 4. Changing what training samples (open problem 3, F2)

- **Kotar & Tuckute, *Model connectomes* (arXiv 2504.21047)** and **Aw, Kotar et al., *Zero-shot world models* (arXiv 2604.10333):** an inherited sparse connectivity prior (an "evolutionary outer loop") makes a small-data learner match or beat controls.
- **Bearing.** P343 showed that choosing among samples cannot beat their consensus. The lever is the prior, i.e. the dictionary, and a connectome *is* a change of dictionary.
- **Hypothesis F2a.** Initialising first-layer units on the hyperplanes that a *population* of previously trained nets used (an inherited dictionary) lowers the path norm of the true function relative to its competitors. It should then raise held-out accuracy on real data where the true function is cheap.
- **Test.** The six real datasets of Spike 213, against random initialisation and against a kernel-preconditioned baseline.

## 5. Tools that make the programme stronger

- **Strongly polynomial LP (OpenAI preprint, interpreted by MOSEK TR-1-2026 as facial reduction on the homogeneous self-dual embedding).**
  - Every path norm in Spikes 217–223 is an LP.
  - MOSEK's reading: the extremal-pricing step recovers the *optimal complementary partition*, i.e. which dictionary atoms are active. That is exactly the "description" in our law.
  - **Use.** Report the active set (support size) with each PN, as a second description-length candidate; and scale the LPs to n = 8.
  - **Caution:** the strong-polynomiality claim is unrefereed. MOSEK explains the method under its Assumption 3.1 but does not verify the claim.
- **`pmocz/noether` (Apache-2.0):** Lean 4 proofs of properties of JAX code (conservation, equivariance, linearity). **Use for E4.** Prove that our reduced-flow code is invariant under the rescaling orbit (the premise of P296) and under input permutations: properties of the *code*, not only of the mathematical model.
- **Combinatorics on words** (Andrieu, arXiv 2603.07816, low factor complexity and Sturmian words; Abdullah & Hamoud, arXiv 2506.12150). This is a ready-made family of *minimal-complexity* sequences for the recurrent version of the law. **Test R1:** GRUs completing ambiguous continuations of Sturmian prefixes should prefer the continuation with the lower factor complexity at a β that matches P341.
- **Approximate symmetries in networks (de Cabo & Lacasa, arXiv 2612.16632).** Relaxed automorphisms; a tool for A10 (identifiability: how far a trained net is from the symmetric minimum circuit).

## 6. Noted, low bearing on the theory

- **Casto, Ivanova, Fedorenko & Kanwisher, *TiCS* 2026, "What does it mean to understand language?"** Deep understanding exports from the language network to world-model systems. This is F3 context: it frames "meaning from form" as a question of which system holds the cheap description.
- MoE routing predictability (about 90% next-token ceiling; harness/inference only).
- MES-KV (Zenodo, engineering).
- Layer pruning by copula veto (arXiv 2612.17189).
- Tsuki (nightly self-distillation; harness idea).
- Geometrical matter (arXiv 2612.16429) and Property (T) / the Zimmer program (arXiv 2612.17293, which proves invariant smooth metrics): Synesism-side mathematics and physics, noted for that repository.
- **CLA-1 (Constructor):** self-report with no code, weights or benchmarks. **Not used.**
- The x.com post could not be read (HTTP 402).

## Order of work

1. **A1, β as an annealing schedule:** the most direct route to deriving the constant; existing code; cheap.
2. **C1, convergence predicted by the law:** turns the theory into an interpretability prediction about every Plato's-Key-style result.
3. **T1, the transformer's dictionary as a multiscale smoother:** closes the main gap in coverage.
4. **F2a, an inherited dictionary:** the first F2 step aimed at the lever the law identifies.
5. **Then:** R1 (Sturmian words), the causal-inner-product certificate, a Noether proof of the flow's invariances, and support size alongside PN.
