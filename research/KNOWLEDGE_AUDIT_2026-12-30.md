# Knowledge audit, 2026-12-30: what the knowledge graph knew and the repository did not

**Why this exists.** On 2026-12-30 an annotation in `research/references/2026-12-30b/2611.32095.md` called the paper's citation of an ETH refutation "unverified". It was not. Egon's shared mind had recorded the refutation on 2026-11-01 (memory #12217, frontier watch):
- OpenAI announced a 2^{o(n)} algorithm for 3-SAT;
- the anthropics/formal-math repository added a Lean 4 formalization of it ("A 2^o(n) Time Algorithm for 3-SAT");
- the Computational Complexity blog covered it as "The Exponential Time Refutation".

The annotation was written without querying the knowledge graph first. That broke Bruno's standing rule "distilled knowledge first when researching". The agent's training data ends before October 2026, so any event after that point is visible to it only through the shared mind.

Bruno's question was whether semplex keeps rediscovering known results instead of moving forward. This document answers that question for the current headline claims, and records the process change that came out of it.

## Method

1. Shared-mind queries:
   - the semplex insights view of the knowledge graph (open questions, no-go results, prior-art corrections);
   - memory searches for "frontier", "Lean-verified", "simplicity bias" and "cross-polytope";
   - the frontier-watch analyses (memory #12215, #12217);
   - the Antigravity evaluation of 53 URLs (memory #18925).
2. Library full-text search (Mouseion) timed out at 60 s on all four queries, because the PC was under load. The literature check therefore fell back to arXiv (alphaXiv) for the ℓ¹ and box counts.
3. For each headline claim we asked: is the mathematical content already published? If it is, what is left that is ours?

## Findings

| Claim | Prior art found | Verdict |
|---|---|---|
| **Theorem 24 (P534)**, zeros of L_u(M) on Re M = −½ | L_u(M) is the Ehrhart polynomial of the cross polytope. Its zeros were placed on the line by Kirschenhofer–Pethö–Tichy 1999 (via Meixner polynomials) and Bump–Choi–Kurlberg–Vaaler 2000 ("A local Riemann hypothesis"). Higashitani–Kummer–Michałek 2017 restate it with an interlacing proof (Selecta Math. 23, Example 3.3; read). | **Rediscovery.** Our DLMF/Meixner–Pollaczek route is the KPT99 route. |
| Theorem 24, two-sided bound and u ~ M^{2/3} crossover | None found. The bound is a short corollary of the zeros plus a second-moment computation. | New as far as checked. It is a modest result. |
| **Theorem 24b (P539)**, zeros of C_{M,M}(u) on Re M = −½ | {Σv⁺ ≤ 1, Σv⁻ ≤ 1} = conv(±e_i, e_i − e_j) is the classical root polytope of type A, the symmetric edge polytope of K_{u+1}. Its Ehrhart polynomial Σ_k C(u,k)² C(M+u−k, u) is due to Bacher–de la Harpe–Venkov 1997; it agrees with ours exactly for u ≤ 14, M ≤ 19 (checked here). The zeros-on-the-line result is Higashitani–Kummer–Michałek 2017, Example 3.5 (read); it settled a 2011 conjecture of Matsui et al. | **Rediscovery.** |
| Theorem 24b, bound | None found. | New as far as checked. It is a corollary. |
| Conjecture 24c (asymmetric boxes) | {Σv⁺ ≤ p, Σv⁻ ≤ n} = pΔ + n(−Δ), so C_{p,n} is the mixed Ehrhart polynomial of a simplex and its reflection. Relevant literature: McMullen's mixed Ehrhart theory; Postnikov 2009 §11 (lattice points of Minkowski sums of simplices); arXiv:2608.16037 (Minkowski sums of cross polytopes). | Reformulated. Read these before attacking it. |
| Razor law depth = tail exponent 2/L (Prop. 19) | Depth-L diagonal or linear networks give ℓ_{2/L}-type penalties: Gunasekar et al. 2018, Woodworth et al. 2020, and work on representation cost. | Known mechanism, already cited. Our new part is the volume-razor exponents (Theorems 18 and 18′). |
| Network prior predicts completions (P536, P537) | Valle-Pérez, Camargo & Louis 2019; Mingard et al. 2021 ("Is SGD a Bayesian sampler?"). | Consistent with known work, already cited. New: exact atlas scale, the tempering exponent T, and a razor beyond the prior. |
| Post-fit drift removes variables (P544) | Implicit bias of GD after separation: directional convergence to max-margin (Soudry et al. 2018; Lyu & Li 2020). | Expected direction under known theory. P544 should be read as a measurement of that mechanism on the exact atlas, not as a new mechanism. |
| Code prior loses to network prior (P547) | Dingle, Camargo & Louis 2018 (LZ simplicity bias in input–output maps); Valle-Pérez 2019. | Related; Dingle et al. is **not yet cited**. Added to the reading list. |
| ETH status | Refuted, October 2026 (memory #12217). | Annotation corrected. semplex canon uses no ETH-conditional statement (grep: none outside the reference notes). |

### Frontier items the mind flagged for semplex that the repository never ingested

Memory #18925 (Antigravity, 2026-12-23) marked these as TRIAL for semplex. None appears in the repository:
- arXiv:2611.16182 (Li), "Same-State Pairs Make One JEPA Proof of the Platonic Representation Hypothesis Vacuous". **Read in full here.** Its lesson applies to semplex's "Plato's Key" spikes (110–115, P238). An agreement score computed through a fitted rotation certifies that an aligning rotation exists, not that the representation is unique. Alignment needs an explicit gauge source: paired samples of effective rank k for the continuous gauge, and anchors or component semantics for the permutation gauge. Next action: check which alignment statistic P238 used, and whether it can be passed by orthogonal minimizers.
- arXiv:2612.32776 ("Shannon's Ruler", a learnable-structure measure), the Rosetta-neuron scaling laws (semplex P319 measured Rosetta units scaling as m^0.87), arXiv:2612.30467 (weight averaging drops exclusive knowledge), and arXiv:2611.27149. These are triage only; they still have to be read.

## What this says about Bruno's question

- **Rediscovery happened, and it was in the mathematics, not in the experiments.** The two orthogonal-polynomial theorems of this week re-proved known zero-location results for two classical polytopes. Two things should have caught this, and neither ran:
  - a library or graph search for "Ehrhart polynomial roots Re = −1/2";
  - the attribution sentence already in `charter/LITERATURE_REVIEW.md` ("classical … Bump–Choi–Kurlberg–Vaaler"). It was written, but the papers were never read.
- **The empirical programme is not rediscovery.** Its framing is built on cited prior work: the prior-versus-SGD literature and the implicit-bias literature. What it adds are exact measurements on the atlas.
- **The real failure is in the workflow.** The knowledge graph had the information. The agent did not ask it, and the graph's full-text search was unavailable (it timed out) when the agent finally did.

## Process change (binding from now on; added to `AGENTS.md` as rule 9)

Before writing that something is "new", "open", "first", "unverified" or "the state of the art":
1. query the shared mind and knowledge graph (memory search, plus the knowledge-research view for the topic);
2. search the library's full texts;
3. if those are unavailable, run an external literature search and say in the note that the graph could not be queried;
4. record in the annotation which queries were run.

A theorem's novelty claim needs a named search with no hits, not just an absence of known counterexamples.

## Follow-up the same day: gap K1

**P238 against the gauge objection of arXiv:2611.16182.**
- **The objection.** An alignment score computed through a fitted rotation certifies only that some aligning rotation exists. If the paired samples have effective rank r < k, a residual O(k − r) gauge remains (Li, Theorem 2).
- **Our test differs.** Spikes 108/115 fit centred Procrustes plus scale on the seen inputs. They then score whether the rotated donor key writes the donor's answer on held-out disagreement points, against random and shuffled maps. That is an out-of-sample functional test, not an in-sample residual.
- **The rank condition.**
  - At n = 8, every task has 64 seen inputs, more than both widths (8 and 32).
  - On the six real datasets, the seen sets have 21–47 cells. For the tanh8 → relu32 pair on breast_cancer (21 cells < 32), the receiver-side span is not full. Up to O(32 − 21) of the frame is fixed only by the hidden data, not by the pairs.
  - All other real-data cells meet r ≥ k.
- **The other gauge.** Li's permutation gauge is irrelevant: Procrustes allows any orthogonal map, so relative permutations are included.
- **Unpaired alignment.** The Gromov–Wasserstein version (Spike 171, P299/P300) uses Nerode minimality, i.e. no symmetries. That is the "component semantics" resource of Li's ledger.
- **Verdict.** P238 survives: its claim is about relative frames, fixed by paired samples of full rank, and is validated out of sample. Caveat: breast_cancer tanh8 → relu32 has rank 21 < 32.

**Prior art read** (`charter/LITERATURE_REVIEW.md`, sixth batch):
- Dingle et al. 2018 (read);
- Fink 2026, an exact Occam razor in deep-layered machines. It was indexed in `charter/LITERATURE_ATLAS.md` months ago and never read, which is the failure rule 9 targets;
- Mingard et al. 2025 (structured report only, to be read in full). P536/P537's "trained ≈ prior" is that line of work on an exact atlas. Our new content is the departures from it: T, the essential-variable razor, and its post-fit origin;
- the four frontier items flagged in memory #18925.

**Still open in K1.** The library full-text checks for Theorems 7, 12, 15 and 18 timed out again (60 s). An alphaXiv search for exact prior-volume asymptotics with irrelevant inputs found Fink 2026 and Fink's exact output distribution (arXiv:2606.11965), neither of which gives a u log u law. A full read of Mingard 2025 is pending.

