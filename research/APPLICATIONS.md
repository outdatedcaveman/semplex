# From the theory to uses: what is shown, what is missing

This note maps the programme's results onto three uses: interpretability, training practice, and open questions in semantics, cognitive science and computer science. It tracks gaps F1–F3 (criterion E5, "Applies", in `STATUS.md`). Each line says what a result *does*, how strong the evidence is, and the next test that would make it useful to someone outside the project.

## 1. Interpretability: reading the algorithm off a trained model (F1)

| Use | Result | Evidence | Missing |
|---|---|---|---|
| **Extract the automaton a sequence model computes** | Nerode refinement of hidden states recovers the exact automaton in 27/32 GRUs, using the network's behaviour only. Standard geometric clustering gets 9/32, and 0/32 with the oracle state count. | P307 (Spike 180, pre-registered) | Transformers (Spike 184: small transformers underfit, so no verdict; on the 5 that fit, extraction was never exact and the certificate correctly abstained, P315); pretrained LMs in context; a head-to-head with L*-based extraction (Weiss et al. 2018) |
| **Know when an extraction can be trusted, without labels** | If the machines extracted at three resolutions agree, the extraction was exact in 24/24 cases | P308 (Spike 181) | Recall is 24/27; untested off GRUs |
| **A second label-free certificate (mean width)** | The minimum over meaning pairs of centroid distance / summed mean widths separates exact from inexact extractions (AUC 0.96) and certifies 2 of the 3 exact models stability missed | P342 (Spike 212) | Off GRUs; combined certificate tested prospectively |
| **Know *why* naive interpretation fails** | States separated only by long words must sit within 2m/(LΛᵏ) of each other (proved), and trained nets sit within ~2× of that bound. Geometry therefore merges the deep-Nerode pairs (AUC 0.78), which is the predicted failure. | P303 (Lean), P304, P307 | — |
| **Find which internal coordinates mean the same across models** | Two independently trained nets are aligned exactly from distance matrices alone, because a minimal automaton has no symmetry (proved) | P299, P300 (Lean, no axioms) | Pretrained models; ROSETTA (2610.12871) shows that with only low-rank shared structure the alignment becomes local, which bounds this use |
| **Diagnose whether an LM has grasped a process, without labels** | In Olmicro 275M/810M, the semantic margin of in-context geometry tracks in-context competence (ρ 0.91 over 12 cells) | P302, P305 | A prospective test, i.e. predicting competence on *new* processes before measuring it |
| **Which mechanism a Boolean net uses** | The minimal circuit sides with the net in 73–81% of its departures from the kernel; selection among isomers follows weight-space volume | P127–P128, P271 | Real tasks beyond the six datasets of P258 |

**Update (Spikes 186, 189).** Transformers that fit (9 of 16) are *never* extracted exactly, and the certificate gave its first false positive (P317). They do not run the automaton as a small state machine, which is consistent with positional shortcuts. Units shared across seeds (Rosetta units, after Dravid et al. 2026) carry the held-out computation (P319).

**Update (Spike 216, P347).** Removing positional embeddings does not help: 0 of 7 fitted NoPE transformers extract exactly. The mean-width certificate abstains on all 16.

**Assessment.** This is the strongest application line, but so far it is a *recurrent-net* tool. Extraction with a certificate is a working tool on small recurrent nets. Its distinctive part, which no prior method has, is the *reason* it works: graded Nerode geometry. The next step that matters is a pretrained transformer.

## 2. Training: making models generalise better, or choosing them without labels (F2)

| Use | Result | Evidence | Missing |
|---|---|---|---|
| **Predict where a net will generalise, before training** | A reduced flow (local residual-correlation update, Adam-scaled) predicts trained nets' held-out completions at the seed ceiling at n = 6, n = 8, widths 8–128 and on 5/6 real datasets. Scored per run, its predictions in 8 never-trained cells were all within 0.03 (task-level r = 0.955). | P257, P258, P261, P292, P316 | Large models and real data, prospectively |
| **A cheap proxy for what training will choose** | Minimum ℓ₁ path norm (an LP, no training) matches nets' completion 76% of the time, and is proved to equal minimal weight-decay cost on the rescaling orbit | P282, P296 | Exceeding the 76% ceiling (P286) |
| **A label-free post-training Occam step (Nerode distillation)** | **Refuted:** exactly minimising a low-data GRU's behaviour lowers held-out accuracy slightly (−0.018). The network's bias toward fewer meanings is soft, and forcing exact minimality discards information. | P312 (Spike 182) | A tolerant minimisation, or a regulariser that *pushes* toward fewer meanings during training |
| **A soft Nerode-consistency regulariser** | Merging states the network itself treats as equivalent beats merging random pairs by +0.11, but loses 0.065 to plain training. The selection is meaningful; the net's own early equivalences are too noisy a target. | P318 (Spike 187) | Late onset or weaker λ; equivalences from a teacher |
| **Where weight decay and width move the representation** | **Refuted:** no width/weight-decay law predicts the number of active sign patterns. Weight decay does not shrink small nets toward the minimum circuit. | P314 (Spike 178) | — |

**Update (Spikes 192–195).** The flow law holds prospectively at n = 8 (P324). The circuit share predicts seed behaviour within MAE ≤ 0.10 at n = 8, 10 (P321). Teacher-derived Nerode merging loses to plain distillation (P323), and selecting the smallest extracted machine gains only +0.006 (P325). The stability-plus-fidelity certificate is sound (P322).

**Assessment.** The flow is a validated *predictor* of what training will do, which is useful for diagnosing data gaps before training. It is not yet a training *improvement*. F2 is open until a theory-derived step beats a standard baseline.

## 3. Questions outside ML (F3)

| Question | What the programme measures | Status |
|---|---|---|
| **Are syntax and semantics independent (autonomy of syntax)?** | In learned representations of sequential processes, meaning sets the metric (Nerode depth) and syntax (recency) only fills in within a meaning (P294, P297). The two are one geometry, not two modules. A proved bound explains why the geometry is semantic (P303). | Supported for small recurrent learners and in context for a 0.3–0.8B LM (P302, P305). Not yet framed as a pre-registered test against a stated position. |
| **Can meaning be learned from form alone?** | Representations become semantic exactly when the learner grasps the process (P305), and latent prediction rather than reconstruction purifies the semantic geometry (P298). Pixel-only models learn symbolic reasoning (Chu et al. 2611.22820). Form suffices when the objective forces use of content. | Suggestive. It argues that the form/meaning boundary is set by the training objective, not the signal. |
| **Is Occam's razor over meanings a principle of inductive inference?** | Completion of an unseen automaton state goes toward fewer meanings 70% of the time even against a 60–85% majority and against the truth (P313). Frequency does not explain it. | Supported for GRUs (pre-registered). The human version of the same task is the decisive next test. |
| **Minimal description vs learning (computer science)** | Nets' completions are minimum-cost threshold circuits 87% of the time at n = 4, against 54% for random completions (P262). The depth-2 vs depth-3 question shows no advantage at n ≤ 5 (P289). | Supported at small n |

**Assessment.** The programme has the material to answer the autonomy question *empirically*, which the literature mostly argues by thought experiment. What it lacks is a pre-registered test stated against a named position, on human or LM data. Spike 183 is the first step.

## Next tests, by expected value

1. Certified extraction from a transformer (the Spike 60 models), then from Olmicro in context (F1).
2. Nerode distillation at low data (Spike 182), and a semantic-margin checkpoint selector on Olmicro (F2).
3. Minimality vs majority (Spike 183), then the same automata as a human sequence-learning task, if a collaborator with human data is found (F3).
