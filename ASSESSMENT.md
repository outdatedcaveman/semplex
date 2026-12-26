# Where the theory stands (qualitative assessment)

Updated at the end of each work session. The newest entry is first. Numbers are on the status board (`STATUS.md`).

## 2026-12-12, after Spikes 227–233: the law's clock, its architecture-specific energy, and sequences

**What changed.**
- **β runs on the gradient-flow clock (Spike 227, P359).** Halving the learning rate gives the same β at twice the steps, within 0.3%. β is a function of τ = lr·t, a flow quantity. It levels off; the ceiling (fit ≈ 4.7) is not yet pinned.
- **The energy belongs to the architecture (Spikes 228, 230, P357, P360).** On the same tasks, MLPs select by path norm and transformers by local, multiscale smoothness (cube total variation, +0.08 for distances 2–4), not by permutation symmetry. The transformer law is flatter: its seeds agree 52% of the time against 70% for MLPs.
- **Sequences (Spikes 231–233, P361–P363).** Free-running GRUs extend words by minimal description length. They reproduce Sturmian continuations in 69% of runs. On prefixes where complexity and n-gram frequency disagree, they choose minimal complexity in 81% of runs and the frequency favourite in 2.6%, even when a Markov chain generated the prefix. The description-length term dominates the data-statistics term, more sharply than in P341.
- **Refuted:** an inherited first-layer dictionary from synthetic circuits does not help on real data (Spike 229, P358; pooled −0.005). The lever F2 needs is a prior matched to the real task family, not any prior.
- **A method lesson (P361).** An unpenalised log-linear fit diverges under separation and can turn a strong effect into a BROKEN verdict. Laws with near-deterministic choices now use a pre-registered ridge.

**How close to a definitive theory.** The law's form holds in every setting tested: MLPs, GRUs (state and sequence), transformers, n = 4 and n = 6. Its two parameters now have physical readings: the energy is the architecture's dictionary, and β is a flow-time quantity. Still missing:
- a derivation of β(τ) and its ceiling;
- the transformer's exact energy (1.17 vs 1.77 nats/run explained);
- the GRU's own complexity measure (factor complexity against Lempel–Ziv against minimal automaton);
- an F2 gain on real data.

## 2026-12-10, after Spikes 209–215: a unified selection law

**Goal scores:** see `STATUS.md`. New gap U1 (unified law, E2) opened at PARTIAL.

**What changed.**
- **One law, many dictionaries (`research/UNIFIED_THEORY.md`).** A learner completes unseen inputs by sampling P(f) ∝ Σ_d exp(−β·C(d)) in its own dictionary. Kernel behaviour, the consensus law, the path-norm argmin and the fewer-meanings completion are limits of this one law, or the same law in a different dictionary.
- **Supported in three settings:**
  - MLP circuits at n = 4 with exact costs (Spike 210, P340). Cost plus kernel distance gives −2.18 nats/run against −2.40 for the argmin. β is task-independent, and the flow shares the nets' parameters.
  - GRU state machines (Spike 211, P341). The cost share rises monotonically with training, 0.18 → 0.52.
  - The rich-to-lazy regime (Spike 214, P344). Laziness lowers β and raises κ within one law.
- **Its geometric face is real and useful (Spike 212, P342).** Mean width (Crofton) certifies GRU extraction without labels (AUC 0.96; rescues 2 of 3 cases stability missed). Deeper Nerode distinctions are less separated (ρ −0.44).
- **Refuted:**
  - a law-derived seed selector ties the standard one on real data (Spike 213, P343), which the law itself explains;
  - the unit-recruitment derivation of β, since β does not fall with width (Spike 215, P345);
  - the readout ridge as the source of the ReLU residual (Spike 209, P339).

**How close to a definitive theory.**
- Closer in kind: there is now one quantitative statement that the separate results instantiate, and it passed every direct test (11 of 14 held, 3 NEITHER, 0 broken).
- Still missing:
  - the law at n ≥ 6, where exact costs are unavailable;
  - transformers (Spike 216 running: no positional embeddings);
  - a derivation of β. A margin-gap account is the next candidate.
  - an F2 step that changes what training samples, not which sample is picked.

## 2026-12-09 (evening), after Spikes 202–206 and harness work

**Goal scores:** unchanged (E1 75%, E2 70%, E3 75%, E4 72%, E5 50%).

**What changed.**
- **Frequency first, then meanings, confirmed prospectively (Spike 205, P334).** 96% majority completions at step 10 and 72% at step 20, then 61% fewer-meanings by step 300 as the learner fits. Selection becomes semantic as the learner comes to fit.
- **The acquisition advantage does not reach real data (Spike 202, P332).** At 8 bits, flow queries tie kernel uncertainty (+0.002) and beat random (+0.035). F2's positive is synthetic-only.
- **The flow law's ReLU residual is not horizon, step size, readout (Spike 203, P335) or dead units (Spike 206, P336).** Momentum and weight decay remain the candidates.
- **GRU units are attractors (Spike 204, P333).** Turnover bursts plus retraining leave tuning at 0.97, so drift could not be induced by weight perturbation twice over. Drift needs changing data, not weight noise.
- **Harness.**
  - egon#38 merged (FTS corruption fix, bm25 search); it awaits deploy and an index check on the PC.
  - ai-ensemble#31 adds Thresholdout and an eval blind-spot audit; it awaits merge. The memory-recall evaluator was rewarding indexes that merely list memory names.

**Where the theory stands.** The prediction side is strong and stable. The application side has a clear boundary: the theory's foresight helps where kernels mis-model nets, which so far occurs on synthetic tasks, not on these real ones. The semantic-selection story now has a confirmed time course.

**Next.**
1. Flow with Adam momentum and weight decay (A3 residual).
2. Drift under a slowly changing input distribution.
3. Pick real tasks where flow and kernel disagree in advance (F2).
4. The PC deploy of egon#38 and the mind-outage root cause, from the PC session.

## 2026-12-09, after Spikes 196–201, plus harness work

**Goal scores:** E1 75%, E2 70%, E3 75%, E4 72%, E5 50% (was 33%).

**What changed.**
- **The flow law is prospective from n = 5 to n = 10 (Spikes 192, 198; P324, P328).** Every cell was within 0.03, with r 0.92–0.93. The one open issue is a small, consistently positive bias, larger for ReLU.
- **First training application that beats a standard baseline (Spike 199, P327).** At n = 8, querying labels where the flow's runs disagree beats kernel-uncertainty sampling (+0.011, on 70% of tasks) and random (+0.038).
  - It does not carry over to n = 6: on synthetic tasks it ties (P326), and on six real datasets it ties as well (+0.0003; P329), while still beating random by +0.056.
  - The value of the theory is foresight *where the kernel mis-models nets*. F2 is partial; closing it needs real data at higher n.
- **Two pre-registered tests missed, both instructively.**
  - Spike 197 (P330): weight noise did not make GRU units drift, so the geometry-under-drift test after Sylte et al. got no verdict.
  - Spike 201 (P331): a frequency phase does precede meaning-minimisation, but it is over by step 100. The pre-registered window (step 300) missed it.
- **Harness (Bruno: architecture sources must improve Egon).**
  - egon#38 fixes a real mind bug: unattributed memory inserts could fail with "malformed" or corrupt the FTS index (six internal writers). It also makes the mind's search tool rank by relevance instead of recency.
  - ai-ensemble#31 adds a reusable holdout (Thresholdout) to the self-improvement loop, after MinRSI's long-lineage reversal.
  - Seven more mappings (Ark, WhiteMatter, Loop2Vec, EMS, SWE-PreTrain, Adam-mini, representation size) are posted as proposals.
- **Mind availability.** Intermittent outages were escalated over the mind bus and blackboard to the PC's claude-code. Direct session messaging was blocked by the device-trust rule.

**Where the theory stands.** The predictive core is now broad and prospective: the flow law (n = 5–10), the circuit share (n = 8, 10), certified extraction for recurrent nets, and a semantic representation geometry with a proved bound. Applications have a first real win (data acquisition at n = 8) with a clear boundary: it helps where kernels fail. The meaning-over-frequency story now has a time course: frequency first, briefly, then meanings.

**What is weak.**
- F2 holds only on synthetic n = 8 tasks.
- The flow law's residual bias is unexplained.
- Two tests were mis-specified (a drift manipulation too weak; a phase window too late).
- Transformers are still not extractable.

**Next.**
1. Real-data active learning at n ≥ 8, e.g. binarise real datasets onto 8 bits.
2. Explain the flow's positive bias (ReLU larger).
3. Re-run drift with pure turnover (no task gradient between days), and the phase test at steps 10–100 with more seeds.
4. Follow up the harness proposals with the PC sessions.

## 2026-12-07 (later), after Spikes 191–195

**Goal scores:** E1 75% (was 67%), E2 70%, E3 75%, E4 72%, E5 33%.

**What changed.**
- **E1 moved: A4 closed (Spike 194, P321).** At n = 8 and 10, the share of minimum circuits outputting 1 predicts the share of trained seeds doing so within MAE 0.06–0.10. It beats the kernel's sign and a calibrated kernel in every cell. The n = 10 cell passed narrowly (0.099).
- **The flow law scales (Spike 192, P324).** At n = 8, with predictions committed before training, the law was within 0.024 in 8/8 cells (r = 0.92). There is a small, consistent over-prediction (+0.017).
- **A sound extraction certificate (Spike 191, P322).** Stability plus ≥ 99% fidelity to the network gives 24/24 certified models exact (recall 0.89), and removes the earlier false positive.
- **Training applications: still empty, now with a diagnosis.**
  - Spike 193 (P323): teacher Nerode merging loses 0.30 to plain distillation.
  - Spike 195 (P325): selecting the smallest extracted machine gains only +0.006.

  Across four tries the pattern is clear. Turning *meaning structure* into a loss contracts hidden states against the readout. As a selector it adds little when candidates are close.
- **Literature.** Attention-simplicity (a simplicity bias carried by dynamics from a linear initialisation) and the scime problem atlas are useful for positioning: our results bear on its "NTK vs finite width", "circuit interpretability" and "depth" problems. Bol loops and Beckmann maps are noted; neither is relevant to the content.

**Where the theory stands.** As a *predictive* theory of what training does, it is now strong:
- The selection mechanism is a stated dynamical law, verified prospectively at n = 5, 6 and 8 (P316, P324).
- Its input-level consequence (the circuit share) predicts seed behaviour at n = 8 and 10 better than kernels (P321).
- Representations of processes are semantic, with a proved geometric bound (P303).
- Recurrent models can be read out exactly, with a sound certificate (P307, P322).

As a *corrective* tool for training it has not delivered. The honest reading may be that its training value is foresight, i.e. knowing before training where a net will generalise and why, rather than a new loss.

**What is weak.**
- Transformers are still not extractable.
- F2 has no positive result.
- A3's residual over-prediction is unexplained.
- n = 10 is reached only for A4, not for the flow law.

**Next.**
1. **Use the foresight directly (F2, re-framed).** Pre-register a data-selection test: the flow law chooses which labels to collect, at the inputs where the predicted completion is least certain or most kernel-divergent. Compare with random and uncertainty sampling. That is active learning driven by the theory.
2. **The flow law at n = 10** and on real data, prospectively.
3. **Transformers:** train to fit with more capacity or a state-tracking curriculum. Or accept and explain P317 with the attention-simplicity lens (softmax is lookup-biased).
4. **The human study (F3)**, if a collaborator is found.

## 2026-12-07, after Spikes 185–190

**Goal scores:** E1 67%, E2 70% (was 50%), E3 75%, E4 72%, E5 33%.

**What changed.**
- **E2 moved: A3 closed (Spike 185, P316).** Spike 177's bias came from the estimand. A majority of flow runs is more Occam than one run, which is the consensus law acting on the predictor itself. Scored per run, the unchanged flow predicted 8 never-trained cells (fresh tasks; widths 16 and 32; tanh and ReLU) all within 0.03 (max 0.027), with task-level r = 0.955. The Occam pull is now derived from a stated dynamical law and verified prospectively. That is E2's test.
- **A5 closed, by refutation (Spike 190, P320).** There is no kernel-first phase at width 8 either. The pull rises from the first steps. E2's count benefits from a negative answer, and that should be read as "a question settled", not as "a phenomenon explained".
- **Applications: two negatives and a qualified positive.**
  - **Transformers (Spike 186, P317).** Those that fit (9/16) are never extracted exactly, and the certificate gave one false positive. Certified extraction is so far a recurrent-net tool.
  - **Soft Nerode regulariser (Spike 187, P318).** It beats random merging by +0.11 but loses 0.065 to plain training. F2 is still empty.
  - **Rosetta units (Spike 189, P319; Dravid et al. 2026).** Units shared across seeds carry the held-out computation (+0.05 under ablation). In small nets they are nearly half of all units (∝ m^0.87), not the sublinear 0.5–0.7 of LLMs. Polarisation is weak.
- **A human version of Spike 183** is drafted (`research/HUMAN_COMPLETION_PROTOCOL.md`). It needs participants and a collaborator.

**Where the theory stands.**
- *Explains* (E2) is now substantially met for the Boolean mechanism. The pull toward minimal circuits is predicted, quantitatively and prospectively, by a local residual-correlation flow, which is proved to be block steepest descent (P291), with path-norm structure on the rescaling orbit (P296).
- What remains in E2 is representational: what the hidden layer encodes (A9, A10) and the atlas of concepts (A12). It is no longer the mechanism of selection.
- On applications the picture is sobering but informative. The theory reads recurrent models well. It does not yet improve training, and it does not read transformers. The transformer failure is itself a finding: fitting an automaton at fixed length is not running it.

**What is weak.**
- Only one of three attempts at a training improvement showed any signal, and that was only relative to a control.
- The certificate is not yet sound on transformers.
- The flow law is verified prospectively only at n ≤ 6.

**Next.**
1. **Transformers trained on varied lengths**, which rules out positional shortcuts, before re-trying extraction. Also tighten the certificate with a held-out behaviour check.
2. **A prospective flow-law test at n = 8 and on real data** (the A3 extension).
3. **A teacher-derived Nerode target for training**: equivalences from a well-trained model, not the student's own.
4. **The human study**, if a collaborator can be found.

## 2026-12-06 (night), after Spikes 177–184: E2/E3 tested head-on, and an applications line opened

**Goal scores:** E1 67%, E2 50%, E3 75% (was 50%), E4 72%, E5 Applies 33% (new).

**What changed.**
- **E3 moved: A6 closed (Spike 179, P311).** The consensus law holds at n = 8 at width 32 (graded 0.939 vs kernel 0.860) and on cost-4 targets (three hidden units) at widths 8 and 32 (ρ 0.76–0.78). The margin over the kernel halves at cost 4, but the correlation with seed shares does not weaken.
- **E2 was tested head-on and did not close.**
  - **A3, prospective law (Spike 177, P310).** Predictions committed before training hit 0.002 in one cell and over-predicted by about 0.045 in three. Task by task, r = 0.93. The flow knows *which* tasks pull to Occam, but its level is biased at width 16, by a bias that looks systematic and so correctable.
  - **A5, two phases (P309).** Refuted outside its original cell: at width 16 there is no kernel-first phase, and the pull grows from the start.
  - **A9 (Spike 178, P314).** No width/weight-decay law for the number of hyperplanes. Weight decay does not shrink small nets toward the minimum circuit.

  E2 stays at 50%. The honest reading is that the *mechanism* is captured (the flow is at the seed ceiling everywhere) but not yet as a calibrated *law*.
- **Applications (new criterion E5, gaps F1–F3; `research/APPLICATIONS.md`).**
  - **Interpretability works on GRUs (Spikes 180–181, P307, P308).** Extracting the automaton by Nerode refinement of behaviour recovers it exactly in 27/32 GRUs, against 9/32 for geometric clustering and 0/32 even with the oracle state count.
    - Geometry fails exactly on deep-Nerode pairs (AUC 0.78), as the proved bound P303 predicts.
    - Stability across resolutions certifies the extraction without labels (24/24).
    - This is the first result here that a practitioner could use directly, and the theory explains *why* it beats the standard method.
  - **Training: first test refuted (Spike 182, P312).** Exact minimisation of a low-data net's behaviour makes it slightly worse (−0.018). F2 is still open.
  - **Transformers: no verdict (Spike 184, P315).** The recipe underfits them. On the 5 that fit, extraction was never exact, and the certificate correctly abstained.
  - **A question outside ML, partly answered (Spike 183, P313).** When completing an unseen state with fewer meanings goes against a 60–85% majority and against the truth, learners still choose fewer meanings 70% of the time. Occam over *meanings* is a selection principle, not frequency. This closes P306's confound. When syntax and semantics coincide, selection is semantic too, so the Boolean asymmetry is a gap between norms and meaning counts, not a preference for syntax.
- **Literature.** ROSETTA (2610.12871) bounds our alignment result: global alignment needs a rigid shared quotient. Pixel is All You Need (2611.22820) supports meaning-from-use over a specific symbolic form.

**Where the theory stands.** On the user's worry: E3 moved for real (one gap closed). E2 did not, but now for a *known* reason rather than for lack of tests: the flow is right about which tasks pull to Occam and about the mechanism, and wrong by about 0.045 in level. Two E2 sub-claims (two phases, a hyperplane-count law) are refuted. That shrinks E2 to its defensible core: a calibrated prospective law.

On applications: one real tool now exists. It is certified behavioural extraction for recurrent models, derived from a theorem. There is also one settled empirical question: learners prefer fewer meanings over frequency. Training improvement is still empty.

**What is weak.**
- The extraction success is on small, perfectly trained GRUs.
- Transformers are untested in practice, because they underfit.
- The prospective law's bias is unexplained.
- F2 has only a negative result.
- P313 is one architecture, and the class-count difference is mostly 1.

**Next.**
1. **Calibrate the flow's width scaling** on old cells, then re-predict fresh cells. If |error| ≤ 0.03, A3 closes and E2 moves.
2. **Transformers trained to fit** (longer training, curriculum), then certified extraction; then Olmicro in context. A pass would make F1 a general tool.
3. **A training application that pushes softly** rather than projecting: a regulariser toward fewer Nerode classes during training, or a semantic-margin checkpoint selector on Olmicro.
4. **Spike 183 for transformers and as a human sequence-learning task**, stated against frequency-based accounts of induction.

## 2026-12-06 (end of day), after Spikes 174–176, P303, and the disk cleanup

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 72%.

**What changed.**
- **Why learners place states by Nerode depth: a proved bound, nearly saturated.**
  - P303 (Lean): with Λ-Lipschitz letter updates, an L-Lipschitz readout and output margin m, states first separable after k letters are at least 2m/(LΛᵏ) apart.
  - Spike 174 (P304): trained GRUs sit about 1.9× above this minimum, with distance decaying 1.18 per depth step against Λ ≈ 1.20.
  - The graded semantic geometry is the *least* separation the learner's dynamics permit, set by the shortest separating word. That explains P297 (worst-case, not average) and the decay with depth.
- **Real LMs (Spike 175, P305).** Across Olmicro 275M and 810M and every layer, the semantic margin tracks in-context competence (ρ 0.91), and scale makes the geometry more semantic in every automaton. Layers become Nerode-organised only where the model infers the process exactly. Semantic geometry is the signature of understanding.
- **Selection when syntax = semantics (Spike 176, P306).** Learners complete a never-observed state toward fewer meanings (76%), not toward the truth (24%). This is confounded with a majority-output default: in the 10 discriminating cases, the split is 50/50.
- **Infrastructure.** The session's fixed disk allowance had been eaten by caches. Clearing re-downloadable model and dataset weights and the pip cache restored 3.5 GB → 14 GB. Pip caching is off, spikes now delete downloaded weights, and the lesson is in the mind.

**Where the theory stands.** The unification line now has a *mechanistic* core:
1. representations of a grasped process are semantic (P294–P298);
2. that geometry is the near-minimal geometry allowed by a proved Lipschitz–margin bound in terms of Nerode depth (P303, P304);
3. semantics is what learners share, identifiable without pairs, with symmetry-breaking guaranteed by minimality (P299, P300);
4. it forms first (P301);
5. it is the signature of understanding in a general LM across scale and layers (P302, P305).

Selection remains the open side: syntactic norms for Boolean completion (P280–P287), and an Occam-like but confounded preference for automata completion (P306).

**What is weak.**
- No *upper* bound: near-saturation of P303 is observed, not proved.
- P305's contrast rests on one perfectly inferred automaton.
- P306 cannot separate meaning-minimisation from frequency.
- Step 2 of the path-norm derivation is still open.

**Next.**
1. **Prove near-saturation**, or an upper bound under minimal-norm training. Combined with P303, that would make the graded Myhill–Nerode geometry a two-sided theorem.
2. **Construct automata where minimality and majority conflict** in many cases, to settle whether selection follows meaning (P306).
3. **Give the LM more automata it can infer exactly** (longer contexts, the 1.4B and 2.7B sizes within the disk budget), to test P305's contrast beyond one automaton.

## 2026-12-06 (late night), after Spikes 168–173, P296, P300

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 72%.

**What changed.** The unification line produced the programme's sharpest results so far.
- **Learners are aligned by meaning alone (Spike 171, P299).** Two GRUs trained from different seeds are run on *different* inputs and compared only through their state-distance matrices. Exact Gromov–Wasserstein matching then recovers every state correspondence in all 16 automata.
- **Why it always works is a theorem (P300, Lean, no axioms).** A Nerode-minimal automaton has no symmetries, so semantic minimality guarantees the symmetry-breaking that unpaired identifiability requires (Syrota et al.). Learners agree on which state is which *because* they agree on meaning.
- **The learned metric is logical, not statistical (Spike 168, P297).** It follows the *shortest* separating continuation (ρ 0.77), not how often random continuations separate states (0.46).
- **Universal in gated learners, absent without gates, purified by latent prediction (Spike 169, P298).** LSTMs match GRUs (16/16). The tanh-RNN is half syntactic. A JEPA-style latent-prediction objective cuts the syntactic residue by 60%.
- **Meaning comes first (Spike 172, P301).** The semantic frame forms in the first ~300 steps and is shared across learners from step 100. The syntactic trace is there from the start, not added later.
- **A real LM in context (Spike 173, P302; Olmicro-275M, approved).** On unseen automata, the LM's default code is surface recency. But its semantic margin tracks how well it infers the process (ρ 0.72), and where inference is perfect, its last layer is Nerode-organised (0.81 vs 0.28).
- **Formal and Boolean side.**
  - P296 (Lean): on the rescaling orbit, the minimal ℓ₂ weight cost is the ℓ₁ path norm. With P291, steps 1 and 3 of the path-norm derivation are proved.
  - P295: an order-free Nerode count is the best semantic predictor of completions (32%) and tracks the path norm (ρ 0.61), but selection follows syntax.
- **Literature:** 11 sources. Kim's "Plato's Key over training" and Syrota et al.'s identifiable unpaired alignment directly shaped Spikes 171–172.

**Where the theory stands.** The unification thesis now has a precise, multi-part form, each part tested:
1. **Representations of a grasped process are semantic.** Gated learners place states by Nerode depth (logical, worst-case distinguishability), with syntax as residue within meanings.
2. **Semantics is what learners share.** It identifies each learner's states in another's without pairs, and a theorem guarantees this for minimal automata.
3. **Semantics is acquired first,** within a few hundred steps.
4. **Semantic geometry is the signature of understanding.** In a general LM it appears to the extent the process is grasped.
5. **Selection among completions follows a syntactic norm** (the ℓ₁ path norm), which is itself correlated with semantic stability.

The asymmetry between representation (semantic) and selection (syntactic) is the most important open structural question.

**What is weak.**
- P302 rests on one small LM, CPU-limited, with a fixed layer. The last-layer semantic cases are exploratory.
- Step 2 of the path-norm derivation is unproved.
- No theorem yet for *why* gradient learners embed Nerode depth.

**Next, ranked.**
1. **Why Nerode depth?** Prove, in a linear gated-RNN model trained to fit next outputs exactly, that two states first separated at depth k must differ in hidden space by an amount decreasing in k. Then test the predicted functional form.
2. **Olmicro, properly.** A layer sweep; larger sizes (810M); automata whose outputs depend on long history, so that recency heuristics fail and inference must be semantic.
3. **The asymmetry.** Does a learner's *selection* among completions also become semantic when the task is sequential (completion of partial automata), where representations are semantic?
4. **Step 2 of the path-norm proof.**

## 2026-12-06 (night), after Spikes 164–167, P291, and the turn to syntax–semantics unification

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 72%.

**What changed.**
- **A new axis: the unification thesis, made testable.** The programme's founding position is that syntax and semantics are logically connected, not independent. The work so far was almost entirely syntactic (circuits, norms, weights). Two first tests:
  - **Learned representations are graded Myhill–Nerode structures (Spike 167, P294).** In GRUs trained on automata, the distance between learned states is set by *meaning*: how soon some continuation separates two states, i.e. graded Nerode distance (median ρ 0.81). Surface recency barely matters (0.19), and this holds in 16 of 16 automata. Within a single meaning, the geometry is syntactic (ρ 0.47: the history trace). So semantics organises the representation's metric and syntax fills in where semantics is silent. Myhill–Nerode says states *are* semantic classes; this result says the learned *distances* respect semantic distance as well. As far as the sources read here go, that is a new, graded form of the classical theorem, observed in learners.
  - **Selection is syntactic but semantically grounded (Spike 166, P293).** The ℓ₁ path norm that nets minimise correlates with the semantic stability of the completed function (total influence, ρ 0.58 within tasks). Semantics alone is a weak predictor (26%), and combining it adds nothing. Nets choose by the syntactic face of a connected pair.
- **The mechanism is uniform (Spike 165, P292).** The Adam-scaled local residual-correlation flow is at the seed ceiling in every regime tested: Boolean widths 8 and 32, and noisy sparse XOR.
- **The path-dependent quarter (Spike 164, P290).** Choices the static norm misses are decided in steps 30–100, not at initialisation. The reduced flow captures about half of them.
- **Proof progress (P291).** Step 1 of the path-norm derivation is proved in Lean: the flow's update is exactly block steepest descent, with dual value Σⱼ rⱼ‖gⱼ‖.
- **Olmicro** is recorded as an open testbed for doing all of this on real language models (hybrid recurrent/attention, 1,707 checkpoints).

**Where the theory stands.** Two arrangements of syntax and semantics are now measured:
- **representations:** semantics is the metric, syntax is the residue (P294);
- **selection:** a syntactic norm is the operative variable, correlated with semantic stability (P293).

The unification thesis therefore survives its first tests. The two levels are connected in both settings, but asymmetrically: what is *represented* is organised semantically, and what is *chosen* is governed by a syntactic norm. That asymmetry is itself a substantive, falsifiable refinement of the thesis.

**What is weak.**
- P294 rests on GRUs and small automata.
- P293's semantic measures were chosen a priori. The *right* semantic quantity for completion might be a different one, e.g. continuation-based (Nerode-like) for functions too.
- Steps 2–3 of the derivation remain unproved.

**New directions, ranked (ambitious).**
1. **A graded Myhill–Nerode theorem for learners.** Why should gradient learners embed the Nerode metric? Candidate argument: the next-symbol loss makes the readout gradient of a state a sum over continuations weighted by 2^(−depth), so states separable only by long continuations receive exponentially smaller push apart. Test the quantitative prediction: hidden distance ∝ 2^(−k)? Then fit and prove it in a linear-RNN model.
2. **Across learners and scale:** LSTM, tanh-RNN (which lacks the shared trace, P244), the transformer+GRU hybrid. Then Olmicro checkpoints on synthetic automata prompts: does a real LM's state geometry follow Nerode distance, and when during training does it appear?
3. **A semantic objective for completion that mirrors Nerode.** For a partial Boolean function, define the semantic distance between inputs by how soon a restriction separates them, and ask whether nets' completions follow it. This makes the Boolean side match the automata side.
4. **Proof of steps 2–3** of the path-norm derivation (adapting Lyu & Li).

## 2026-12-06 (evening), after Spikes 160–162 and the derivation note

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 72%.

**What changed.**
- **The mechanism is whole again (Spike 161, P288).** Its one clear weakness (94.5% of the ceiling on noisy sparse XOR, P285) came from the reduced flow's simplifications. Give the same local residual-correlation update Adam's per-coordinate scaling, or co-train the readout, and the flow is back at the seed ceiling (1.006 / 0.995). Across every regime tested, the account is:
  - each unit follows the σ′-weighted correlation between its input and the label residual;
  - the step's scaling and the readout's fitting are details.
- **The static objective has a hard ceiling (Spike 160, P287).** None of tanh saturation, optimiser geometry or margin explains the quarter of choices the ℓ₁ path norm misses. The rest is path-dependent: decided by finite-time dynamics on partial data, not by any end-point norm tested.
  - That is a real limit on what a static theorem can say. A "minimum-norm" theorem can account for about 3/4 of the selection; the full selection needs the dynamics.
- **The derivation is written down** (`research/FLOW_PATH_NORM_DERIVATION.md`). The flow's update *is* steepest descent in a block-ℓ∞ geometry (exact), and the dual of that geometry is the ℓ₁ path norm. The transfer from linear models is heuristic, and the note names the four points where rigour is missing. A proof would adapt Lyu & Li's analysis of homogeneous nets to this geometry.
- **Depth (Spike 162, P289).** No family tested at n ≤ 5 is cheaper at depth 3. A7 is deprioritised: depth-requiring targets lie beyond the atlas's reach.

**Where the theory stands.** The explanation is now stable in form:
1. **Mechanism:** the local residual-correlation flow. It is complete and exact at the seed ceiling in every regime tested, once Adam scaling or readout co-training is included where needed.
2. **Static objective:** approximately the minimum ℓ₁ path norm, derived from the mechanism's geometry. It explains about 3/4 of the selection.
3. **Coarse correlate:** minimum circuit cost.
4. **Regimes:** feature learning (mechanism; distribution-level) vs lazy (kernel; per-seed).
5. **Certified:** the symmetry theorem for concrete AdamW, with either gradient.

**What is weak.**
- The proof of level 2 (the steepest-descent transfer).
- The quarter left to the dynamics.
- The flow is still a simulation, not a closed form.

**Next.**
1. **Proof work.** Formalise the block-geometry argument for two-layer homogeneous nets: KKT conditions of the ℓ₁-path max-margin problem as limit points of the block-normalised flow. First on paper, then the finite-dimensional core in Lean.
2. **The path-dependent quarter.** Characterise it at n = 4 by early-time quantities, e.g. which units are recruited first (P246's staged discovery). Ask whether an early-time statistic predicts the choice where the norm fails.
3. **Re-test earlier settings with the Adam-scaled flow** (real data, n = 8, width 128). A uniformly exact simulator across all settings would make E1 essentially complete.

## 2026-12-06 (later), after Spikes 155–159

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 72% (unchanged; A3 and A7 gained evidence).

**What changed.**
- **A derived objective, tested exactly (Spike 155, P282).** The flow normalises each unit's step separately. That makes it steepest descent in a block-ℓ∞ geometry, and for logistic loss such descent tends toward maximum margin in the dual norm, the **ℓ₁ path norm**. A linear program for the minimum-path-norm completion, which knows nothing about training, predicts the nets' choice on 76.5% of n = 4 tasks and their held-out bits at 0.870 (the flow itself 0.889). It has minimum circuit cost 89% of the time. This is the first objective in the programme that is both *derived* and *predictive*.
- **Its ceiling (Spike 159, P286).** Neither a finer convex problem nor wider nets push it past about 76%. The path norm is the dominant bias, and a quarter of choices need another term.
- **Where the mechanism weakens (Spike 158, P285).** On sparse XOR with 400 samples in 16 dimensions, nets partly learn the features and disagree heavily. There the flow is at 94.5% of the ceiling, the first clear drop while features are being learned. It still reproduces exactly *how well* the nets generalise (0.730 vs 0.729, kernel 0.657), but not *which* points each net gets wrong.
- **Spike 156 (P283):** when nets fail to learn, the flow still tracks them at 99%.
- **Depth (Spike 157, P284):** no symmetric n = 5 function is cheaper at depth 3. With P278, depth-requiring targets lie beyond what the atlas reaches.

**Where the theory stands.** The explanation now has a clear and honest three-level form:
1. **mechanism:** the local residual-correlation flow, exact at the seed ceiling in most regimes tested, weaker (94.5%) in noisy feature learning;
2. **objective:** approximately minimum ℓ₁ path norm, derived from the flow's geometry and right three times in four;
3. **coarse correlate:** minimum circuit cost (87–89%).

The programme's original claim, "nets find minimum circuits", is now a corollary of levels 1–2, not the law itself.

**What is weak.**
- The missing quarter of the objective.
- The steepest-descent derivation is heuristic, not proved.
- No depth-requiring targets at accessible sizes.
- The flow drops in the noisiest feature-learning regime.

**Next, ranked.**
1. **The missing term.** On the n = 4 tasks where nets and the path-norm LP disagree, test candidates:
   - finite-time logistic dynamics (LP at finite margin versus the max-margin limit);
   - tanh saturation (an LP over ReLU units, where the path norm is exact);
   - Adam geometry (a sign-descent / ℓ∞ variant).
2. **Prove the steepest-descent transfer** for the block-normalised flow at least in a simplified model (fixed readout signs, homogeneous units), possibly in Lean.
3. **Repair the flow in noisy feature learning:** add a co-trained readout or Adam scaling, and see which restores the ceiling on Spike 158's tasks.
4. **Depth:** non-symmetric n = 5 functions, or n = 6.

## 2026-12-06, after Spikes 152–154, the analytic Theorem 15 and the n = 4 depth proof

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 72%. C1 is now proved for the analytic gradient too.

**What changed.**
- **The objective question has a first positive answer (Spike 152, P280).** Over the 16 completions of each n = 4 task, the completion a net can fit with the **smallest weight norm** is the nets' choice two times in three. Circuit cost, crediting ties, gets one in six; the kernel norm about one in four. A speed prior is refuted (38%). The picture now has two levels:
  - circuit cost selects the *class* of completions (87%, P262);
  - weight norm selects the *member*.
  This is a minimum-norm implicit bias, with circuit cost as its coarse shadow.
- **The mechanism is a law of distributions (Spike 153, P281).** Starting the flow from a net's own initialisation predicts that net no better than any flow run does. Feature-learning nets are predictable as a population, not seed by seed. Lazy nets are individually predictable from their linearisation (above the seed ceiling). So the two regimes differ in kind, not only in degree.
- **Scale outside the atlas (Spike 154, P279).** On raw 64-dimensional handwritten digits the unchanged flow is at 98.6% of the seed ceiling. The kernel is almost as close on this easy data.
- **Formal.**
  - Theorem 15 holds for AdamW with the true partial-derivative gradient of any continuous invariant loss (P277). There is also a general version for any measurable equivariant gradient.
  - A paper proof (P278) shows depth cannot lower threshold-circuit cost at n = 4. Depth questions need n ≥ 5.

**Where the theory stands.**
- **Prediction:** strong, now including continuous inputs.
- **Certification:** strong. Theorem 15 is mechanised for concrete AdamW with both gradients.
- **Explanation:** the account has become layered and honest:
  - a mechanism (the local residual-correlation flow);
  - a regime map (flow vs kernel, distribution vs individual);
  - a best-so-far objective (minimum weight norm, 2/3 at n = 4);
  - circuit cost as its coarse correlate.

  The central claim of the programme should now read: *trained nets implement a minimum-norm-like completion through a local residual-correlation flow, and that completion has minimum circuit cost 87% of the time*. That replaces "nets find minimum circuits".

**What is weak.**
- No theorem.
- The norm objective is measured by training with weight decay on full data, so it is itself a proxy, and it misses one choice in three.
- No depth-advantaged targets exist below n = 5.
- The digits data cannot separate the flow from the kernel.

**Next round: ambitious.**
1. **Exact minimum-norm completions.** For each n = 4 task, solve directly for the minimum ℓ₂ (or path) norm two-layer net fitting each completion, by convex relaxation (the infinite-width ℓ₁-path-norm problem is a convex program over the finite set of threshold units at n = 4). Test whether the *exact* minimum-norm completion predicts the nets' choice ≥ 90%. If yes, that is the theorem statement, and it is provable at n = 4 by enumeration.
2. **A proof attempt.** In the infinite-width, small-step limit, relate the local residual-correlation flow to mirror descent on the ℓ₁ path norm (the known implicit bias of two-layer nets on separable data). The flow's σ′ locality and normalised steps suggest exactly that geometry. If it goes through, P255–P262 and P280 become consequences of one theorem.
3. **Depth at n = 5.** Sample n = 5 functions and search for depth-3 circuits cheaper than depth-2 ones, with a SAT or exhaustive search over small layer widths. Then run the Spike 146 protocol on real depth-advantaged targets.
4. **A harder real-valued dataset**, where nets and kernel disagree (e.g. sparse parities embedded in noise, or CIFAR-like patches), to separate flow from kernel off the atlas.
5. **A per-seed simulator:** a flow that also tracks the readout initialisation and Adam state, aimed at predicting individual seeds.

## 2026-12-05 (night), after Spikes 148–151 and the C1 proof

**Goal scores:** E1 67%, E2 50%, E3 50%, **E4 72%** (from 61%). **D1 and C1 closed.**

**What changed.**
- **Certification debt is paid.**
  - *C1 (P275).* Theorem 15 is now proved in Lean for the concrete AdamW step on ℝⁿ: central-difference gradient, elementwise moments, bias correction and decoupled weight decay. The step's measurability and equivariance are theorems, not hypotheses. For any measurable loss with the task's signed-permutation symmetry, k AdamW steps from a Gaussian initialisation give a symmetric parameter law. The audit shows only standard axioms.
  - *D1 (P274).* The last used Gemini result is dealt with. P150's subspace code replicates (R² 0.98); its single-unit decline does not, and is dropped.
- **The search for a theorem form narrowed further, by refutation.**
  - *Spike 148 (P272):* the flow does not descend circuit cost. Its misses are usually not even local minima of cost.
  - *Spike 151 (P273):* what predicts the misses is a **conflict between the seen cells' linear trend and every minimum-cost circuit**. There the flow misses 87% of the time, against 8.5% elsewhere. The flow is more linear than the minimum circuit overall.
  - The working picture: the flow starts from the first-order (Chow / linear) structure and moves toward circuit structure. Where the two agree it ends at a minimum-cost completion. Where they conflict, it resolves the conflict in a third way that neither predicts.
- **Regime map (Spike 149, P276).** Under GD, the map from flow to kernel is monotone with no uncovered middle. But the crossover comes early, at about 77% of full feature movement. One caveat applies to Spikes 145 and 149: the kernel is compared per net, the flow per task. A seed-matched flow is needed to make that fair.

**Where the theory stands.**
- **Prediction and universality:** strong.
- **Certification:** much stronger. The symmetry theorem is fully mechanised for concrete AdamW, and every borrowed result is replicated or dropped.
- **Explanation:** an exact mechanism and a complete, monotone regime map. But the *law* it implements is not circuit-cost minimisation. Four theorem forms are refuted at n = 4:
  - unconditional minimum cost;
  - a kernel fixed point;
  - local descent in cost;
  - linear extrapolation on the disputed bits.
  The empirical rule that survives is "minimum cost unless the linear trend conflicts". That rule identifies where the flow fails, not what it does there.
  - This is a real change in how the programme should frame its central claim. The Occam pull toward minimum circuits is a strong *correlate* of the mechanism (87–88% at n = 4), not its objective.

**What is weak.**
- No theorem, and the right objective is still unknown.
- The regime comparison is asymmetric.
- No target where depth matters.

**New directions, ranked.**
1. **Find the flow's objective.** On the n = 4 conflict tasks, enumerate the 16 completions and score each by candidate objectives: margin of the best width-8 tanh fit, path norm, the minimum number of units with bounded weights, and a linear-plus-circuit mixture. Ask which one picks the flow's completion on both the agreeing and the conflicting tasks.
2. **A seed-matched flow,** started from each net's own initialisation, to make the regime comparison symmetric and to test per-seed prediction.
3. **A depth-3 compiler** (A7).
4. **Analytic-gradient Theorem 15** (`fderiv` of an orthogonally invariant loss) and a concrete sign-pattern readout. These are optional refinements of C1.

## 2026-12-05 (evening), after Spikes 143–147 and 2507.22394

**Goal scores:** E1 67%, E2 50%, E3 50%, E4 61% (no gap changed state; A3, A7, D1 gained evidence).

**What changed.**
- **The regime map is complete on both sides (Spike 145, P269).** With plain gradient descent in the lazy limit, a net *is* its linearisation (99.7% agreement), and the tangent kernel beats the flow by 14 points. In the feature-learning regime the flow beats the linearisation. Spike 138's puzzling lazy-arm result was an Adam effect. The theory can now say *which* account applies when: kernel when lazy, local residual-correlation flow when features learn.
- **Two candidate theorem forms were refuted. That is progress, because it rules them out.**
  - *Unconditional minimum cost* (Spike 143, P267). The 13% of n = 4 runs that miss the minimum are structured. They happen five times as often where the initial kernel favours a non-minimal completion, yet almost never *at* the kernel's completion. Every miss is exactly one cost level above the minimum, about one bit away, and nets make the same miss.
  - *Kernel-level fixed point* (Spike 144, P268). The completion matches ridge regression with its own final tangent kernel in only 70% of runs. The fixed point lives at the level of features plus logistic readout, not in a linearisation.
- **Depth.** On 3- to 5-bit parities, depth-2 and depth-3 nets complete held-out inputs identically (98%; Spike 146, P270). The layer-wise flow still sits at the ceiling. A target that *needs* depth has not been found yet; that requires a depth-3 circuit compiler.
- **Certification (D1).** Gemini's isomer volume law (P131) replicates under pre-registration (r = 0.72, p = 0.005; Spike 147, P271). Together with Spike 142, two of D1's three used results are now replicated; only P150 remains.
- **Literature.** I read 2507.22394 (sequential circuits as generalized symmetry) in part: introduction, Section II and Outlook, not the proofs. It is relevant to Synesism's physical face (non-invertible, fusion-categorical symmetry from a local sequential process). For semplex it is only an analogy: the minimal automaton is a non-invertible coarse-graining of a sequentially computed state.

**Where the theory stands.**
- **Prediction:** strong.
- **Universality:** strong.
- **Explanation:** a mechanism with a complete regime map, quantitatively exact on both sides, and verified exhaustively at n = 4 to produce minimum-cost completions at the nets' rate. What a theorem must look like is now much sharper:
  - (i) it is stated for features and logistic readout, not a kernel;
  - (ii) its conclusion is "minimum cost unless the initial kernel points to a non-minimal completion, in which case one level above". The second clause is falsifiable, and it is what the 13% misses look like.
- **What is weak:**
  - still no proof;
  - no target where depth matters;
  - C1 (the Lean bridge) is untouched this session;
  - P150 is unreplicated.

**New directions, ranked.**
1. **Theorem, revised form.** At n = 4, test the conjecture "the endpoint is a local minimum of cost under single-bit changes on held-out inputs, reached from the kernel's completion". Check it exhaustively against Spike 139's 1,000 runs, misses included. If it holds, try to prove it for two-unit targets.
2. **The α crossover.** Interpolate α between 1 and 100 under GD, and test whether the flow-to-kernel transition is sharp and where it sits relative to first-layer movement.
3. **A depth-3 compiler** in `netsolve`, to find targets whose minimum circuit is cheaper at depth 3. Then rerun Spike 146 on them.
4. **D1:** replicate P150. **C1:** start the Lean bridge (the scalar structure on ℝ and the measurability of the GD step).

## 2026-12-05 (later), after Spikes 138–142

**Goal scores:** see `STATUS.md`. D1 moved OPEN → PARTIAL. A3, A9 and A12 gained evidence without changing state.

**What changed.**
- **From mechanism toward law (Spike 139, P262).** At n = 4, where every completion's circuit cost is known exactly, the flow picks a minimum-cost completion 87% of the time. Nets do so 88% of the time and a random consistent completion 54%. The choice is a near-fixed point: 97% of runs keep it when the flow runs ten times longer. This is the first link between the mechanism and the Occam law that does not depend on sampling circuits. It is an exhaustive verification at small n, not a proof.
- **The account can fail, and where (Spike 138, P263).** When training is made lazy, the flow drops to 93% of the seed ceiling. That is the first pre-registered failure of the reduced model, and it is the failure the feature-learning reading predicts. But the other half of the prediction broke: the nets' own initial tangent kernel does not take over. It predicts lazy Adam nets *worse* than the flow does.
- **Depth (Spike 140, P264).** The mechanism composes layer-wise. At depth 3, each unit moving by its correlation with the residual it receives (backpropagated for inner units) reaches 99% of the ceiling, and the inner layer's flow matters (+9 points).
- **Representation, replicated (Spike 142, P265).** This was the basin switch. Gemini's width-compression result replicates under pre-registration, with a chance level: 94% of compressed units are minimal-determining-set units or coarsenings of them, against 33% for random threshold units. With spare width a third fold.
- **Automata (Spike 141, P266).** Any recurrence removes the transformer's depth limit. Gating only sharpens agreement with the shared state (0.96 → 0.998).

**Where the theory stands.**
- **Prediction and universality:** strong.
- **Explanation:** a layer-wise mechanism with a located boundary. It selects minimum-cost completions at the nets' rate exhaustively at n = 4. The chain "local residual-correlation flow → stable completions → minimum circuit cost" is now verified link by link at small n.
  - The missing piece is a proof of the middle-to-last step, and an account of the 12% where flow and nets both miss the minimum.
  - The lazy regime remains unexplained for Adam.
- **Representation (A9):** the hidden layer's content depends on width. Under compression it is the minimal circuit's units; with spare width it is a mixture. The function-level flow is what stays constant across both.

**What is weak.**
- No proof yet.
- The layer-wise flow at depth 3 is close to normalised gradient descent, so it shows what is *not* needed (Adam, weight decay, a co-trained readout) more than it isolates a new principle.
- H138.3 broke: the lazy side has no account.
- Only two-unit threshold targets at depth 3.
- C1 (Lean bridge) is untouched; D1 still has the real-data-circuit item.

**New directions, ranked.**
1. **The 12% misses.** At n = 4, characterise the tasks where the flow (and the nets) pick a non-minimal completion. If the misses have a structural signature (e.g. ties in a local correlation score), that signature is the condition a theorem needs.
2. **Proof attempt.** In the exact-readout limit, write the condition for a completion to be a stable fixed point of the function-level flow. Check it against all 200 tasks of Spike 139.
3. **Lazy side.** Add a plain-GD lazy arm and larger α, to separate "Adam is not kernel flow" from "residual feature learning".
4. **Depth-requiring targets (A7):** parity-like functions at depth 3.
5. **D1:** replicate the real-data circuit results; **C1:** the Lean bridge.

## 2026-12-05, after Spikes 136–137 and 128, and the 8-link literature batch

**Goal scores:** see `STATUS.md` (no gap changed state; A3 and A12 gained evidence).

**What changed.**
- **The mechanism passed both of the tests that could have shown it to be generic or a width-8 artefact.**
  - *Activation-specific (Spike 136, P259).* Run with ReLU's hard σ′ window, the flow predicts ReLU nets at their seed ceiling; run with tanh, it predicts tanh nets at theirs. Swapping costs 2–3 points. On the cells where tanh and ReLU nets disagree, each model sides with its own activation (59% vs 5%). So the flow is not "any smoother that fits the data": σ′ is where the activation's inductive bias enters. This is the mechanism-level reading of Teney et al. (2611.03756).
  - *Width (Spike 137, P261).* At width 32 and 128, 10–60× the minimum circuit's size, the unchanged flow sits at 99.7% and 99.5% of the ceiling. Wider nets agree with each other more, and the model rises with them; the kernel does not.
- **Automata (Spike 128, P260).** One GRU layer on top of the failing depth-4 transformer fits all 16 automata, removes the late-position error, and lands in the shared GRU belief state (transfer 0.998). Transformer failure is a depth limit on maintaining the state, not on finding it.
- **Literature.** Of the 8 links, three bear on semplex:
  - Teney et al.: the activation as inductive bias, now tested in Spike 136.
  - H-JEPA: collapse of slow features, relevant to the state hierarchy (A12).
  - UFO: representation-compressibility regularisation, a candidate push toward minimum circuits.
  Three bear on Synesism rather than semplex: the HOD-dichotomy paper, Blass 1983 on cohomology and choice, and the Hodge Lean formalisation. They are flagged in the mind (memory 15723). The X post could not be retrieved.

**Where the theory stands.**
- **Prediction:** strong; now across n = 6 and 8, widths 8–128, tanh and ReLU, and real data.
- **Universality:** strong.
- **Explanation:** a mechanism that is empirically exact for two-layer nets in every regime tested so far, and that tracks architecture (the activation) the way nets do. What it lacks is the step from "simulates nets" to "explains why minimum-like circuits win": a derivation.
  - Earlier results constrain the form a derivation can take. Units do not collapse onto circuit hyperplanes (P246, Spike 47). So the theorem must be stated at the function level: which completion the flow's fixed points select. A unit-level theorem would be false.

**What is weak.**
- **No theorem.**
- **Depth.** Two layers only. A third layer forces a choice of what "residual" means for an inner layer, and the reduced flow then edges toward gradient descent itself. The test has to be designed so it can still fail.
- **No lazy-regime control.** All nets use standard parameterisation. A lazy-scaled readout, where the kernel should win, would locate the boundary of the account.
- **Basin concentration.** Spikes 122–137 are all on A3, apart from 126 and 128 on A12. That was deliberate: Bruno asked to focus on the mechanism. Still, rule 6 calls for a switch soon.
- **Certification debt** (D1, C1) is untouched.

**New directions, ranked.**
1. **Function-level derivation.** In the exact-readout limit, write the flow as an ODE on the predicted function over unseen cells. Find its fixed points for two-unit threshold targets at small n, numerically and exhaustively, and see whether they coincide with the graded circuit consensus or with the flow's own completions.
2. **Lazy boundary.** Run the same nets with a 1/m-scaled readout (lazy) against standard parameterisation, and ask whether the reduced model stops predicting exactly where the kernel takes over.
3. **Depth 3**, with a falsifiable layer-wise flow: inner layers move by the local correlation with the *backpropagated* residual, without Adam and with an exact readout.
4. **Basin switch:** D1 replications or the C1 Lean bridge, or the UFO-style compressibility penalty as an intervention on A9.
5. **Automata:** ablate attention in the hybrid; derive gated sharing from Jacobians (P250).

## 2026-12-04 (night), after Spikes 123–134: the mechanism

**Goal scores:** see `STATUS.md`. A3 (mechanism) has moved from open to partial; the closing criterion asks for a derivation.

**What changed.** The weakest pillar, E2 Explains, has its first positive account. Ten pre-registered spikes took it from "a list of exclusions" to a **mechanism that reproduces trained nets as well as they reproduce each other**:
- **Where:** early first-layer feature learning reshapes the kernel. The eNTK at step 100 already completes the circuit (P247), and freezing the first layer there keeps most of the pull.
- **What:** each unit follows the *local* (σ′-weighted) correlation between the inputs and the *label residual*:

  sign(a_j) Σ (y − p) σ′(w_j·x + b_j) [x; 1].

  One giant step is not enough (P248). Without the residual the flow collapses (P251). Without locality it fails (P256).
- **How well:** a reduced model, with only this flow and an exact readout, predicts trained nets at the seed ceiling (0.943 vs 0.942, P256), and prospectively at n = 8 at 99.6% of the ceiling (P257). Both times it beats the minimum-circuit majority, which now reads as an *approximation* to what this dynamic computes.

**Where the theory stands.**
- **Prediction:** strong.
- **Universality:** strong. Shared codes and shared states hold up to rotation.
- **Explanation:** now has a mechanism, empirically exact up to seed noise for two-layer nets on Boolean tasks. It is not yet a theorem. The circuit-selection law (C19′/C23) becomes a *consequence* to be derived from it: the stable configurations of the local residual-correlation flow on threshold targets.

**Added in Spike 135 (P258):** on six real datasets the mechanism also predicts nets at the seed ceiling (5 of 6). It *explains* Breast Cancer and Diabetes, where the circuit majority had lost to the kernel. The "kernel-like" datasets are simply where the circuit majority is a poor approximation to the flow.

**What is weak.**
- No proof yet.
- Width 8 and two layers only.
- Spike 128 (transformer + GRU layer) is still running.
- Certification debt (D1 replications, C1 Lean bridge) is untouched.

**New directions, ranked.**
1. **Theorem.** Write the flow as an ODE on unit hyperplanes, and show that for two-unit threshold targets its stable fixed points with an exact readout are the minimum circuit's hyperplanes. Check candidate counterexamples numerically first.
2. **Scale.** Test the reduced model prospectively at width ≥ 32, with ReLU, and with three layers, where the flow must be stated per layer.
3. **Real data beyond binarised cells.** Run the flow on raw real-valued inputs.
4. **Automata.** Derive why gated learners share the history trace from their Jacobians (P250). Finish Spike 128.
5. **Certification:** D1 and C1.

## 2026-12-04 (late), after Spike 122

**Goal scores:** E1 67%, E2 40%, E3 50%, E4 56% (unchanged).

**What changed.**
- The mechanism question (A3) narrowed again, in a useful direction. The Occam pull is **function-first** (P246): held-out outputs move toward the circuit majority during the exit from the kernel phase (steps 30–100), while the hidden units are still aligning.
- Unit discovery does happen, staged, one hyperplane at a time, as saddle-to-saddle and AGF predict. But it comes *after* the pull and predicts the outcome only weakly.
- So the favourite story, "nets find the circuit's units and the function follows", is refuted on the atlas.
- In parallel, another session ran Spikes 120–121 (Synesism T4 bets, both refuted). Claim IDs were reconciled: this session's Spikes 118–119 are now P244 and P245.

**Where the theory stands.**
- Prediction (E1) is solid on clean tasks, and decent on real data and at n = 8.
- The universality side is strong: a shared code up to rotation, biased toward the circuit, and for automata a shared state.
- Explanation (E2) is still a list of exclusions: not noise, not the initial kernel, not the Fisher razor, not unit-first discovery. The exclusions now point at one place: the first non-kernel *function* update.

**New directions, ranked.**
1. **Function-level derivation of the pull.** Measure the direction of the function's change at the kernel-exit (steps 10–60), against the circuit majority, the kernel and other consistent completions. Then test whether a simple rule predicts that direction from the data alone, e.g. a second-order (beyond-NTK) term in the training dynamics, or the AGF utility of whole completions rather than units.
2. **Derive the gated history trace** (from Spike 118) from the GRU/LSTM equations.
3. **Depth intervention for transformers** (recurrent layer or scratch-pad).
4. **Real data:** test class imbalance as the explanation for Breast Cancer; repeat Spike 101 at 8 bits.
5. **Certification:** D1 replications; the Lean bridge (C1).

## 2026-12-04, after Spikes 100–119

**Goal scores:** E1 Predicts 67%, E2 Explains 40%, E3 Scales 50%, E4 Certified 56%. A2 (real data) is closed; A9 (what the hidden layer represents) has moved from open to partial.

### What the theory now says

1. **Prediction (Boolean atlas).** Trained nets go where the *majority of minimum circuits* goes.
   - This held on clean synthetic targets before. It now also holds on 4 of 6 real datasets (P225) and at n = 8 (P238).
   - The earlier real-data failure was largely a predictor artefact, from voting with only 3 circuits.
   - It predicts *what nets do*, not that they generalise better: on most real tasks the nets themselves lose to the kernel.
2. **A shared code.** Different nets, across seeds, tanh/ReLU and widths 8/32, hold the *same* hidden code up to one rotation (Plato's Key, P232). That shared code leans toward the minimum circuit, and the lean survives control for confidence (P235). This is the strongest link so far between "all models converge on one representation" and the pull toward small circuits.
3. **Automata: one shared state.** Recurrent learners share one state up to rotation, exactly enough that one network's state can continue in another (P233). Its parts:
   - the **minimal automaton**, as an exact coarse-graining;
   - a **fading trace of the last few letters**, which is stable (P240) and identical across *gated* learners (GRU, LSTM; P244) but not ungated ones;
   - a metric organised by the current **output**, not by how distinguishable futures are (P234).

   Transformers reach this state, more so with a belief-state objective (P236, P239), but lose it after about 25 composition steps (P241, P245).
4. **Mechanism (still the weakest pillar).** We know three things the Occam pull is *not*:
   - training noise or symmetry entropy (P226);
   - the initial kernel (P230);
   - the Fisher razor in its defined form (P231).

   It arises at zero temperature, from label-driven dynamics after the kernel phase, and that is where it has to be derived.

### What changed in this period

- The irreversible-automata line was stuck on *measurement*. Every static Gram test was confounded (P224). Two new instruments replaced static alignment with a *functional* test: Plato's Key transport and the null module `cerp.gram_nulls`. That unblocked it.
- The literature sweep was productive once sources were tested rather than summarised: Plato's Key, NextLat, partially canonical axes and epiplexity all became experiments.
- The atlas gained an information coordinate: epiplexity rises with circuit cost (P228).
- Five candidate mechanisms or measures were refuted or found unsupported (P226, P229, P230, P231, P234) and are recorded as such.

### What is weak

- **E2 Explains (40%)** has no derivation yet. Every positive result is a regularity, not a theorem.
- **Real data:** the circuit account predicts nets on 4 of 6 datasets, and Breast Cancer is unexplained (not noise, P228).
- **Scale:** n = 8 is still small; width beyond 32 and depth beyond 2 layers are untested for the circuit pull.
- **Certification (E4):** Gemini's unregistered results (D1) and the Lean bridge (C1) are untouched in this period.

### New directions, ranked

1. **Mechanism of the Occam pull (A3).** Derive it in the smallest setting where it occurs, two-unit targets at n = 4 to 6. Track which circuit's basin training enters after the kernel phase, using Plato's Key to measure distance to each minimum circuit during training. Pre-register a dynamical prediction: the order in which units lock onto circuit hyperplanes.
2. **Why gating makes the history trace universal.** Derive the trace from the GRU/LSTM update equations (a linearised fading-memory kernel) and test the prediction against the measured trace. This would be the first *derived*, not observed, invariant of learned state.
3. **A transformer intervention for depth.** Add one recurrent layer, or a scratch-pad, to a 4-layer transformer. Test whether the ~10% saturation and the 25-step horizon disappear while the state stays shared. This turns P245 from a description into a causal claim.
4. **Real data at scale.** Breast Cancer's cell-level class imbalance (3 of 28 positive cells) as the next candidate explanation. Repeat Spike 101 at 8 bits.
5. **Certification debt.** Replicate the Gemini results the theory uses (D1). Close the Lean bridge for Theorem 15 (C1).
