# Experiment tree (spikes 11–42)

Each node is a spike. A child builds on what its parent established; siblings are co-equal options of one decision. Nodes with verdicts are **frozen**: never edited, only branched from. Statuses as of 2026-11-13. Reports: `experiments/SPIKE_NN_REPORT.md`.

```
11  volume at the circuit level                           frozen: volume fails for mechanisms
└ 12  width invariance under AdamW                        frozen: core invariant to width
  └ 13  margins and t* containment                        frozen: margins weak
    └ 14  Curie bias (orbit mass ∝ |orbit|^β)            frozen: β ≈ −2…−6
      ├ 15  transfer to modular addition                  frozen: transfer failed; inheritance held
      └ 16  kernel-limit account                          frozen: inheritance ≈ kernel limit; no-transfer lemma
        └ 17  bias is unit-level; CSP introduced          frozen
          └ 18  symmetric subspaces attract; CSP gains    frozen: decoys accepted
            └ 19  universal semiring measure; calibrated CSP; attraction before settling   frozen
              ├ 20  selection vs building; MI tilt        frozen: tilt constant (tanh); ReLU none
              │ └ 21  tilt over training; ratchet ablation           frozen: starts at 0, locks in by step 100; not a w₂ ratchet
              │   └ 22  leaky ReLU, movement (C10)                   frozen: C10 refuted
              │     └ 24  oddness vs saturation (C11)                frozen: both broken; homogeneity singled out
              │       └ 27  positive homogeneity (C12)               frozen: C12 refuted
              │         └ 28  indicator alignment (C13), prospective  frozen: all three held
              │           └ 29  trained-scale R²; tilt vs generalization  frozen: tilt anti-correlates with held-out accuracy
              │             └ 30  initial-kernel account of generalization   frozen: kernel prior + positive learning update; 29's cost is a confound
              │               └ 31  Walsh-degree spectral bias (C16)          frozen: C16 refuted; spectrum matching wins; balanced-accuracy caveat
              │                 └ 32  exact init-prior Bayes posterior (SLT)  frozen: describes nets best; nets beat it 24/24
              │                   └ 33  feature learning vs tilt (C18)        frozen: feature learning necessary; tilt not shown to carry the gain
              │                     └ 34  compiler as prior (Occam, C19)        frozen: competitive but coarse at n = 4; not where training moves
              │                       └ 35  compiler at n = 6, certified Occam   frozen: priors separate; nets move toward Occam (exploratory)
              │                         └ 36  replication + lazy-regime width arm   frozen: replicated 4/4; widening moves back toward the kernel
              │                           ├ 43  when: kernel-smoothed target first, Occam later? (H-J)   frozen: two phases held; Occam from step ~30
              │                           ├ 44  depth: do three-layer nets side with Occam more? (H-K)   frozen: H-K refuted at matched params
              │                           └ 45  external validity: 4 other target classes + 4 real datasets   frozen: holds on clean classes; refuted on real data
              │                             └ 46  exact cost–error frontier under label noise (C20′)   frozen: dose–response held; C20′ not supported
              │                           ├ 47  constrained collapse: hidden layer onto a minimum circuit's cells (C21; uses census G9)   frozen: C21 refuted
              │                           ├ 48  scale: the Occam pull at n = 8 and 10 (uses compile_partial, G3)   frozen: persists, shrinks with n at fixed labels per dimension; 0.94 with more data
              │                           │ └ 49  consensus law: nets output what every minimum circuit agrees on (C22)   frozen: adherence 0.98–0.99, invariant; kernel edge small in sparse cells
              │                           │   └ 50  graded consensus: share of minimum circuits vs share of seeds (C23)   frozen: graded part held; single-net prediction 0.91–0.93
              │                           │     └ 51  nets as rational nonmonotonic logic: Cut, Cautious and Rational Monotony (C24)   frozen: cumulative ≈95%, Rational Monotony 85%, stubborn
              ├ 23  distance-matched choice test (from 19 arm 1)     frozen: symmetry and information both steer single steps
              ├ 25  less strict CSP at low labels (from 19 arm 2)    frozen: certificates fail at power; anisotropic smoothness
              └ 26  lawful completion of algebra; Curie transfer (C8(c), from 14 and 20)   frozen: Curie transfers (β = −1.85); lawful 9.6× chance
```

Spike 26 builds on two parents: the Curie estimator of 14 and the selection/building contrast of 20. It hangs under 19 because 19 is their nearest common resolved node.

## Second track: Gemini on `master` (spikes 37–42), merged 2026-11-13

Run in parallel by Gemini from the Spike 10c state; renumbered at the merge (original numbers in quotes). None was pre-registered, so every verdict is exploratory. These nodes are on the compiler / Lean / real-data front, not on the generalization basin above.

```
10c  rule search fixed (shared root)
├ 37 ("11")  volume within an element (H-B, n=3); width compression (H-D)    exploratory: r = 0.67; 86–89% clean or coarser
├ 38 ("12")  CSIR causal-circuit distillation                                 demonstration
│ └ 40 ("14")  PlayTennis, Breast Cancer case studies                         exploratory: small kernel-verified circuits
├ 39 ("13")  C1 statistical lift; XOR6 grokking (H-C); n=5 depth-3 (H-E)      exploratory: 0/48 rejections; H-C negative
└ 41 ("15")  Ur-Compiler benchmarks                                           exploratory: 0.23–0.66× flat-BDD gates
  └ 42 ("16")  scaling: n=16 SAT-CEGAR, width coarsening at n=8, XOR6, LRAT net checker   exploratory; Lean wall at pbToExpr O(2^d)
```

## Third track: concepts from human judgment

```
52  canonical form of a moral concept (Moral Machine pilot)   frozen: no verdict (24 cells < 40); exploratory: single weighted rule
53  symmetry group → concept geometry (C29): 14 models' weights + THINGS-fMRI   frozen: circles held; tensor row broken (additive); shared grain finer than taxonomy
├ 54  semantic products in Neuronpedia sparse codes                        frozen: H54.3 broken (additive, structured residue); H54.1–2 neither
├ 55  justice as person-permutation invariance (C30)                         frozen: H55.1 broken (verdict readable in 2/7); C30 untested
│ └ 56  C30 with the models' own verdicts (6 small models, CPU)           frozen: H56.2–4 held (names 3–5% of verdict variance); H56.1 neither

## Fourth track: the atlas and periodic table of concepts (FOUNDATIONS §9)

```
57  closure (C32) and economy (C31) on Krohn–Rhodes automata (GRUs)        frozen: H57.3–4 held; H57.1, H57.2 broken; H57.5 neither; probe: minimal automaton exact
├ 58  causal power (interventions), characters, topology, cost incl. A5     frozen: H58.1–3, H58.6 held; H58.4 neither (A5 → χ4); H58.5 broken
├ 59  semantic primes as lexical elements (14 models' weights)              frozen: H59.1–2 broken; H59.3 held but non-specific (control)
├ 60  readout representation (C31') vs minimal faithful; GRU vs transformer  frozen: H60.2, H60.6 held; H60.1, H60.5 broken; → C31''
├ 61  data-driven lexical atoms across 14 models                             frozen: H61.1 neither, H61.2 broken; shape shared, axes not
├ 62  sufficiency law C31''' prospective (5 new readouts)                    frozen: H62.1–3 broken; predictive-state kernel matches
├ 63  4-layer transformer + curriculum on S4, A5                             frozen: H63.3 held (same geometry); H63.1 neither; H63.2 broken
├ 64  holonomy of model-to-model alignments (sheaf reading)                  frozen: H64.1 broken (no obstruction; common frame); H64.2 held
├ 65  continuous: S^2 vs RP^2 tracking                                       frozen: no verdict (fit); exploratory C36 (double cover)
├ 66  predictive-state law, formal (extension pairs, Z6 mod 3, S4_6)        frozen: H66.1–2 broken (degenerate readout); H66.3 held (2-part discarded)
├ 68  C34 in context with tied control                                       frozen: H68.1–3 held
├ 69  C37 formal: predictive structure (tau) fixed beforehand, 17 automata   frozen: H69.3 held (leading component); H69.1–2, 4, 6 broken; H69.5, 7 neither
├ 70  S^2 vs RP^2 redesigned (passable guard)                              frozen: H70.1, 2, 4 held (double cover, C36); H70.3 neither
├ 71  energy vs AGF vs orbit; emergence order; whitened geometry           frozen: H71.4, 6 held (multiplicity decides); H71.2, 3, 5, 7 broken; H71.1, 8 neither
├ 72  input encoding decides the cover (C38)                               frozen: H72.3 broken (cover survives degree-2 input); H72.4 held; H72.1-2 no verdict (A5 fit)
├ 73  smoothness pull (C40); A5 icosahedral letters repaired              frozen: H73.4 held; H73.3 broken (C38 refuted); H73.2 neither; post hoc C41 gated smoothness
├ 74  gated smoothness (C41) prospective                                  frozen: H74.3 held (dihedral ties, cosine only); H74.1-2 neither: seed lottery
├ 75  substrate independence: GRU, Hankel spectral, reservoir, ES          frozen: H75.1-4 held (laws hold for adaptive learners; reservoir shows neither)
├ 76  energy as variational principle (width, noise, acquisition order)   frozen: H76.1-4 broken; pressure selects the smoothest letter action (post hoc C42)
├ 77  Gibbs selection with one exchange rate (C43), frozen params          frozen: H77.1-3 held (98% on new automata; pressure raises the rate)
├ 78  loopholes of C43: learners, unselected automata, frequency, rival     frozen: H78.1-3, 5, 6 held; H78.4 neither (cost not usage-weighted)
├ 79  last loopholes: non-abelian unselected, transformer, ES, derived cost frozen: H79.3 held; H79.1 neither; H79.2 no verdict; H79.4 broken (0.4%)
├ 80  cost form, ES at convergence, non-abelian disagreement              frozen: H80.1-3 held
├ 81  rule beyond groups (random automata, merges, resets)               frozen: H81.1-3 broken (law bounded to symmetric systems)
├ 82  LM number concepts                                                   frozen: H82.1 held (non-discriminating)
├ 83  invariance principle (closure all the way down)                     frozen: H83.1 held (groups); H83.2 neither (monoids); H83.3 broken
├ 84  head of the observable module (irreversible case)                  frozen: H84.1 neither; H84.2 held; H84.3 vacuous; output-generator lead (exploratory)
├ 85  LM whole number spectrum                                           frozen: H85.1 held (marginal); H85.2 held
├ 86  growth-rate race (mechanism of C43)                               frozen: H86.3 held; H86.1, H86.2 neither; H86.4 no verdict; H86.5, H86.6 broken
├ 87  generator principle (C45′), fresh automata + readout control      frozen: H87.1, H87.2, H87.4, H87.5 held; H87.3 broken (readout effect)
├ 88–98 Gemini Master Principle round (see claims/PROPOSED_TRIAGE_2026-11-25.md)  triaged: classes A–D
├ 99  two-sided Gramian W_c+W_o with stay letter (Gemini)                frozen: no verdict (6/312 separable)
├ 100 W_c+W_o on NO_id DFAs; D1 adds W_c, state identity               frozen: no verdict (13/200 separable; P224)
├ 101 BASIN SWITCH → A2: graded consensus on six real datasets           frozen: H101.1-3 held (4/6 beat kernel; P225)
├ 102 A9/A3: symmetry entropy (Langevin T) → fewer units, more Occam?    frozen: H102.1-3 broken (noise turns units on; P226)
├ 103 A9: axis-sensitive circuit-unit matching                            frozen: H103.3-4 held; 1-2 neither (partially canonical; P227)
├ 104 epiplexity: atlas coordinate + kernel-like datasets                 frozen: H104.1-2 held; H104.3 neither (P228)
├ 105 A12: GRU unit axes vs states / W_c+W_o                              frozen: H105.2 broken; H105.4 held (rotation-free code; P229)
├ 106 A3: init kernel aligned to random deep guide                        frozen: H106.1 broken (init kernel not causal; P230)
├ 107 A3/A4: Fisher razor predicts Occam seeds?                           frozen: H107.1-2 neither (P231)
├ 108 Plato's Key on the atlas (rotated hidden keys)                      frozen: H108.2-5 held; H108.1 neither (P232)
├ 109 NEW STEP: Plato's Key for belief states (GRU seeds/readouts/TF)      frozen: H109.1,2,4 held; H109.3 no verdict (P233)
├ 110 invariant metric of the shared state (future / past / output)       frozen: H110.3 broken; 1-2 neither (output-dominated; P234)
├ 111 NextLat transformers: fit and state transfer                        frozen: H111.2-3 held; H111.1 broken (P236)
├ 112 Spike 108 circuit bias vs recipient margin                          frozen: H112.1 held (P235)
├ 113 state granularity: minimal automaton or finer, shared?             frozen: H113.2-3 held; H113.1 broken (shared refinement; P237)
├ 114 4-layer transformers ± NextLat                                      frozen: H114.3 held; H114.2 broken; H114.1 neither (P239)
├ 115 Plato's Key at n = 8 and on real data                               frozen: H115.1-2 held; H115.3 neither (P238)
├ 116 does the shared refinement shrink (long training, weight decay)?    frozen: H116.3 held; H116.2 broken; H116.1 neither (stable; P240)
├ 117 why NextLat transformers fail despite reaching the state            frozen: H117.3 held (state lost with length; P241)
├ 118 refinement across GRU / LSTM / tanh-RNN; transient?                 frozen: H118.1, H118.3 held; H118.2 neither (gated learners share; P244)
├ 119 transformer state loss: depth vs training length                    frozen: H119.1 held; H119.2-3 neither (depth limit, saturates; P245)
├ 128 transformer + one GRU layer: removes the depth limit? shared state?   frozen: H128.1-3 held (16/16 fit, 0 late error, transfer 0.998; P260)
├ 141 hybrid with an ungated tanh-RNN layer                                frozen: H141.1-2 held; H141.3 neither (14/16, transfer 0.960; P266)
├ 122 dynamics of the Occam pull: unit locking vs function pull           frozen: H122.1 broken; H122.2-3 neither (function-first; P246)
├ 123 MECHANISM: early kernel adaptation (eNTK; first-layer freeze)       frozen: H123.1-2 held; H123.3-4 neither (P247)
├ 124 one giant step vs local Chow direction                               frozen: H124.2-3 held; H124.1 broken (iterated, not one-shot; P248)
├ 125 ingredients: residual feedback, optimiser, readout                   frozen: H125.2 held; H125.1 broken; H125.3 neither (local-Chow flow; P249)
├ 126 history refinement: edge? derived by the GRU's linearised update?   frozen: H126.2 held; H126.3 broken; H126.1 neither (P250)
├ 127 fixed points of the pure local-Chow flow vs the circuit              frozen: H127.1 broken (residual feedback essential; P251)
├ 130 greedy residual boosting as a mechanistic predictor of nets          frozen: H130.2 held; H130.1 neither (60% of the gap; P252)
├ 131 back-fitting the greedy model                                        frozen: H131.1-2 neither (63%; locality missing; P253)
├ 129 real data: class-balanced loss (Breast Cancer, Diabetes)            frozen: H129.1-2 broken (imbalance ruled out; P254)
├ 132 REDUCED MECHANISM: local residual-correlation flow, exact readout    frozen: H132.1-2 held (0.943 > circuit 0.903; P255)
├ 133 ceiling and ablations for the reduced mechanism                     frozen: H133.1-2 held (= seed ceiling; locality necessary; P256)
├ 134 reduced mechanism at n = 8 (prospective)                            frozen: H134.1-2 held (99.6% of ceiling; P257)
├ 135 reduced mechanism on the six real datasets                           frozen: H135.1-2 held (ceiling 5/6; explains BC, Diabetes; P258)
├ 136 reduced mechanism across activations (tanh vs ReLU)                  frozen: H136.1-3 held (each sigma predicts its own nets at ceiling; P259)
├ 137 reduced mechanism at width 32 and 128                               frozen: H137.1-3 held (0.997, 0.995 of ceiling; P261)
├ 139 does the flow select minimum-cost completions? exhaustive n = 4     frozen: H139.1-3 held (0.872 vs nets 0.883, chance 0.542; stable 0.971; P262)
├ 138 lazy-regime boundary (alpha = 30)                                    frozen: H138.1-2 held; H138.3 broken (flow 0.931 of ceiling; eNTK not the account; P263)
├ 140 layer-wise flow at depth 3                                           frozen: H140.1-3 held (0.991 of ceiling; inner layer +0.087; P264)
├ 142 [basin switch, D1] H-D width-compression replication with null       frozen: H142.1-3 held (0.94 vs null 0.33; P265)
├ 143 the n = 4 misses: kernel residue?                                    frozen: H143.1, H143.3 held; H143.2 broken (kernel flags, does not pick; P267)
├ 144 is the completion a fixed point of its own feature kernel?          frozen: H144.1 broken; H144.2 neither; H144.3 held (0.70; P268)
├ 145 lazy limit with plain GD: does the kernel take over?                 frozen: H145.1-3 held (nets = linearisation 0.997; P269)
├ 146 parity at depth 3                                                    frozen: H146.1 held; H146.3 broken; H146.2 no verdict (P270)
├ 147 [D1] isomer volume law (P131) replication with null                  frozen: H147.1-3 held (r 0.72 vs p95 0.57; P271)
├ 148 local-minimum / downhill-from-kernel theorem form                    frozen: H148.1-2 broken; H148.3 no verdict (not cost descent; P272)
├ 151 misses vs a linear fit of the seen cells                             frozen: H151.2 held; H151.1 broken (conflict predicts misses 10x; P273)
├ 150 [D1] P150 replication: subspace vs unit code                          frozen: H150.2-3 held; H150.1 neither (subspace yes, unit decline no; P274)
├ 149 alpha sweep under GD: crossover and gap                              frozen: H149.1, H149.3 held; H149.2 neither (early crossover; P276)
├ 154 the flow on raw digits (64-d, real-valued)                           frozen: H154.1 held; H154.2-3 neither (0.986 of ceiling; kernel close; P279)
├ 152 the flow's objective: speed vs cost vs norm vs kernel norm            frozen: H152.3 held; H152.1 broken; H152.2 neither (norm 0.665; P280)
├ 153 seed-matched flow: individual seeds?                                 frozen: H153.1-2 neither; H153.3 broken (distribution law; P281)
├ 155 exact min-l1-path-norm completions (LP)                              frozen: H155.3 held; H155.1-2 neither (0.765 mode, 0.870 bits; P282)
├ 156 sparse XOR in Gaussian noise                                         frozen: H156.1 held; H156.2-3 no verdict (nets did not learn; P283)
├ 157 depth at n = 5, symmetric functions                                  frozen: H157.1-2 neither (no advantage in substance; P284)
├ 158 sparse XOR, d = 16, 400 samples                                      frozen: H158.1-3 neither (0.945 of ceiling; P285)
├ 159 LP convergence: finer dictionary, width 32                           frozen: H159.1, H159.3 broken; H159.2 neither (~76% ceiling; P286)
├ 160 the missing quarter: saturation / Adam geometry / margin             frozen: H160.1-3 broken (no static refinement; P287)
├ 161 repairing the flow on sparse XOR                                     frozen: H161.1-3 held (adam 1.006, cotrain 0.995; P288)
├ 162 depth for XOR-of-halfspaces at n = 5                                 frozen: H162.1 broken (P289)
├ 164 when is the path-dependent quarter decided?                         frozen: H164.3 held; H164.2 broken; H164.1 neither (steps 30-100; P290)
├ 165 Adam-scaled flow on the Boolean settings                             frozen: H165.1-3 held (1.002, 0.997; P292)
├ 166 [unification] semantic vs syntactic complexity of completions         frozen: H166.3 held; H166.2 broken; H166.1 neither (P293)
├ 167 [unification] graded Myhill-Nerode geometry of learned states         frozen: H167.1-3 held (sem 0.81 vs syn 0.19, 16/16; P294)
├ 170 [unification] order-free Nerode count of completions                frozen: H170.2-3 held; H170.1 neither (0.317; rho 0.61; P295)
├ 168 [unification] shortest-separation vs probabilistic Nerode metric      frozen: H168.1, H168.3 broken; H168.2 neither (worst-case metric; P297)
├ 169 [unification] across learners: LSTM, tanh-RNN, NextLat               frozen: H169.1-3 held (gating carries; latent prediction purifies; P298)
├ 171 [unification] unpaired alignment by semantic geometry               frozen: H171.1-2 held; H171.3 no verdict (16/16 perfect; P299, P300)
├ 172 [unification] emergence over training: meaning first?               frozen: H172.1, H172.3 held; H172.2 neither (P301)
├ 173 [unification] Olmicro-275M in context, over pretraining             frozen: H173.3 held; H173.1 broken; H173.2 neither (semantics tracks competence; P302)
├ 174 [unification] the graded Nerode lower bound on GRUs                    frozen: H174.1-2 held; H174.3 neither (1.9x the bound; P303, P304)
├ 175 [unification] Olmicro 275M/810M, all layers, low-recency automata    frozen: H175.2-3 held; H175.1 neither (rho 0.91; P305)
├ 176 [unification] completing a hidden automaton state                   frozen: H176.1 held; H176.2 neither (76% Occam, confounded; P306)
├ 177 [A3/A5] flow law prospective; two phases in four cells           frozen: H177.2 held; H177.1 neither; H177.3 broken (P309, P310)
├ 180 [applications] automaton extraction by Nerode refinement           frozen: H180.1, H180.3 held; H180.2 neither (27 vs 9 of 32; P307)
├ 181 [applications] length repair; K-stability certificate            frozen: H181.2 held; H181.1 no verdict (P308)
├ 179 [A6] consensus law at width 32 and cost-4 n = 8                     frozen: H179.1-3 held (A6 closed; P311)
├ 178 [A9] hyperplane-count law in width and weight decay              frozen: H178.1-3 broken (P314)
├ 182 [applications] Nerode distillation at low data                    frozen: H182.1-2 broken (P312)
├ 183 [unification] minimality vs majority in completion               frozen: H183.1 held (70%; P313)
├ 184 [applications] certified extraction from transformers            frozen: no verdict (5/16 fit; certificate abstains; P315)
├ 185 [A3] flow law, matched estimand, prospective at widths 16/32        frozen: H185.1-3 held (A3 closed; P316)
├ 186 [applications] transformers trained to fit; certified extraction   frozen: H186.1-2 broken; H186.3 no verdict (P317)
├ 187 [applications] soft Nerode-consistency regulariser                frozen: H187.1 broken; H187.2 held (P318)
├ 189 [A9/literature] Rosetta units in Boolean nets                      frozen: H189.3 held; H189.1-2 neither (P319)
├ 190 [A5] two phases at width 8                                          frozen: H190.1 broken (A5 closed negatively; P320)
├ 194 [A4] circuit share predicts seed share (n = 8, 10)                 frozen: H194.1 held (A4 closed; P321)
├ 191 [applications] offset transformers; stability + fidelity certificate  frozen: H191.2 held; H191.1 no verdict (P322)
├ 193 [applications] teacher Nerode merging vs distillation              frozen: H193.1 broken; H193.2 held (P323)
├ 192 [A3/A6] flow law prospectively at n = 8                             frozen: H192.1-2 held (P324)
├ 195 [applications] selection by smallest extracted machine            frozen: H195.1-2 neither (P325)
├ 196 [applications] flow-driven active learning                         frozen: H196.1 held; H196.2 broken (P326)
├ 199 [applications] flow-driven active learning at n = 8                frozen: H199.1-2 held (P327)
├ 198 [A3/A6] flow law prospectively at n = 10                            frozen: H198.1-2 held (P328)
├ 200 [applications] flow-driven active learning on six real datasets     frozen: H200.2 held; H200.1 neither (P329)
├ 197 [F3] drift geometry under weight noise (after Sylte et al.)         frozen: H197.1 broken; H197.2-4 no verdict (P330)
├ 201 [F3] frequency phase before meaning phase                         frozen: H201.1 broken; H201.2 neither (P331)
├ 202 [applications] flow-driven active learning, real data at 8 bits   frozen: H202.2 held; H202.1 neither (P332)
├ 204 [F3] drift under turnover bursts                                   frozen: H204.1 broken; rest no verdict (P333)
├ 205 [F3] frequency phase at steps 10-300, 3 seeds                      frozen: H205.1-2 held (P334)
├ 203 [A3] diagnosis of the flow law's positive bias                     frozen: H203.1 broken (ReLU-specific; P335)
├ 206 [A3] dead ReLU units and the flow bias                              frozen: H206.2 broken; H206.1 neither (P336)
├ 207 [A3] momentum and weight decay in the flow                          frozen: H207.1 broken (P337)
├ 208 [F3] drift under a changing input distribution                     frozen: H208.1 broken; rest no verdict (P338)
├ 209 [A3] readout ridge λ and the flow bias                              frozen: H209.1 broken (P339)
├ 210 [U1] one Gibbs law: circuit cost + kernel distance (n = 4)          frozen: H210.2–4 held; H210.1 neither (P340)
├ 211 [U1] same law in GRU state dictionary; sharpening with time        frozen: H211.2–3 held; H211.1 neither (P341)
├ 212 [F1/U1] mean-width extraction certificate; depth prices geometry  frozen: H212.1–4 held (P342)
├ 213 [F2] law-derived label-free selector on six real datasets          frozen: H213.2 broken; H213.1 neither (P343)
├ 214 [U1] laziness shifts the law from cost to kernel (GD, n = 4)       frozen: H214.2–3 held; H214.1 neither at the bar (P344)
├ 215 [U1/E2] β against width (basin-volume derivation)                frozen: H215.1–2 broken; H215.3 trivial (P345)
├ 217 [U1/E2] exact path norm as the law's cost                         frozen: H217.1–3 held (P346)
├ 216 [F1] NoPE transformers: extraction without the positional shortcut frozen: H216.1 broken; rest no verdict (P347)
├ 218 [U1/E3] prospective path-norm law at n = 6, β frozen from n = 4     frozen: H218.1–3 held (P348)
├ 219 [A11] association inherits partner circle? (label outputs)         frozen: H219.1–3 broken (P349)
├ 220 [A11] same with a recall objective                                 frozen: H220.1–3 held (P350)
├ 221 [U1] one β across optimiser/width/activation; kernel when lazy     frozen: H221.1–3 held; H221.4 neither (P351)
├ 222 [U1/E2] β ∝ a⁻² (init-measure derivation)                         frozen: H222.2 broken; H222.1 neither; H222.3 held (P352)
├ 223 [U1/E2] functional form: PN vs margin vs log PN                   frozen: H223.2 held; H223.1 broken (P353)
├ 224 [U1/E2] β as annealing inverse temperature (GD vs Adam)            frozen: H224.1, H224.3 held; H224.2 neither (P354)
├ 226 [U1/A11] law overlap predicts Plato's Key transfer (C1)            frozen: H226.1–2 broken (P355)
├ 225 [U1/E2] β ∝ log t, prospective to 64k steps                        frozen: H225.1 neither; H225.2 held (P356)
├ 228 [U1/F1] transformer energy = cube total variation, MLP = path norm  frozen: H228.1–2 held (P357)
├ 229 [F2/U1] inherited first-layer dictionary on real data (F2a)        frozen: H229.1–3 broken (P358)
├ 227 [U1/E2] β = β(lr·t)? saturating ceiling β∞                       frozen: H227.1 held; H227.2 neither (P359)
├ 230 [U1/F1] transformer energy: multiscale smoother vs set function     frozen: H230.3 held; H230.1 neither; H230.2, H230.4 broken (P360)
├ 231 [U1/R1] GRUs continue Sturmian prefixes by factor complexity      frozen: H231.1, H231.3 held; H231.2 broken (degenerate fit) (P361)
├ 232 [U1/R1] penalised refit: complexity vs Markov                       frozen: H232.1–3 held (P362)
├ 233 [U1/R1] decorrelated prefixes: complexity vs frequency             frozen: H233.1–3 held (P363)
├ 234 [U1/E2] squared loss freezes β? (margin-flow mechanism)            frozen: H234.1–2 held (P364)
├ 235 [U1/F1] measured representation cost as the energy (TF vs MLP)     frozen: H235.3 held; H235.1–2 broken (P365)
├ 236 [U1/F2] weight tying: frequency vs description length (causal TF)  frozen: void, untrained positions (P366)
├ 237 [U1/F2] NoPE redo of 236                                            frozen: no verdict, nothing fits (P367)
├ 238 [U1/E2] label smoothing caps β (dose-response)                     frozen: H238.1–3 held (P368)
├ 239 [U1/E2] attained margin predicts β (prospective)                    frozen: H239.1–2 neither (P369)
├ 240 [U1/E2] dense β(margin) calibration; Adam prospective              frozen: H240.3 held; H240.1–2 neither (P370)
├ 243 [U1/F2] subliminal completion via mechanism reuse                   frozen: H243.1–3 held (P371)
├ 242 [U1/F2] tying test with ALiBi                                        frozen: no verdict, nothing fits (P372)
├ 241 [U1/F1] scale-free path costs for transformers                      frozen: H241.3 held; H241.1–2 broken (P373)
├ 244 [U1/F1] kernel costs for transformers; seed-noise ceiling           frozen: H244.2 neither; H244.1, H244.3 broken (P374)
├ 246 [U1/F2] mechanism-reuse dose-response                               frozen: H246.1–3 held (P375)
├ 247 [U1/F2] weight tying on n = 4 tasks                                  frozen: H247.1–2 broken (P376)
├ 248 [U1/F2] edit cost predicts mechanism reuse                          frozen: H248.1–2 held; H248.3 neither (P377)
├ 249 [U1/E2] normalised nets, fixed output scale                         frozen: H249.1–3 broken (P378)
├ 250 [U1/E2] Adam under smoothing vs GD margin curve                     frozen: H250.1–2 held (P379)
├ 251 [U1/F1] transformers, 30 seeds per task                             frozen: H251.2 held; H251.1 broken (P380)
├ 252 [U1/E2] directional convergence as β's state variable               frozen: H252.1–2 broken (P381)
├ 253 [U1/F1] transformer readout scale as laziness lever                 frozen: H253.1–2 neither (P382)
├ 254 [F2]    edit-cost donor selection on real data (basin switch)       frozen: H254.2 broken; H254.1, H254.3 neither (P383)
├ 255 [U1/F1] normalisation → sensitivity; min-degree interpolator rates    frozen: H255.1–2 held (P384)
├ 256 [U1/F1] transformer without layer norm                              frozen: H256.1–2 neither (P385)
├ 257 [U1/F1] sharpness as transformer cost                               frozen: H257.1 broken; H257.2 neither (P386)
├ 258 [U1/F1] transformer β over long training                            frozen: H258.2 held; H258.1 neither (P387)
├ 259 [U1/F1] Ising locality of completions                               frozen: no verdict (guard)
├ 260 [U1/E2] noise as selection temperature; error threshold             frozen: H260.1 held; H260.2 broken (P388)
├ 261 [U1/F1] random-init prior vs trained completions                    frozen: H261.2 held; H261.1 broken (P389)
├ 262 [U1/F1] early dynamics of the transformer law                       frozen: H262.1–2 neither (P390)
├ 263 [U1/F1] fitting speed and transformer β                             frozen: no verdict, fast arm unfit (P391)
├ 264 [U1/F2] alignment principle: energy vs truth, per task               frozen: H264.1–2 held (P392)
├ 266 [U1/E2] soft Kan extension: counting ↔ minimising                    frozen: H266.1–2 neither (P404)
├ 265 [U1/F2] prospective alignment: LOCAL vs CIRCUIT families           frozen: H265.1–2 held (P405)
├ 267 [U1/F2] 16-bit alignment, intuitive locality families              frozen: H267.1–2 broken (P406)
├ 270 [U1/F2] AGOP concept energy as a leading indicator                  frozen: H270.1–3 broken (P407)
├ 271 [C1/U1] Plato's-key holonomy across MLPs and transformers           frozen: H271.1–2 neither (P408)
├ 269 [U1/E2] soft Kan extension over the continuous dictionary            frozen: H269.1,3 broken; H269.2 neither (P409)
└ 268 [U1/F2] 16-bit alignment, energy-defined families                  frozen: H268.1–2 held; H268.3 neither (P410)
```
- 121201 (P393, U1) follows 210. All 1,536 fitted seeds agreed with the count winner, but every first shell was unanimous. Seven symmetry classes motivate a stricter test. HELD, HELD.
- 121202 (P394, F2) follows HNG.1. On Pythia-14m, protecting 0 and 5 scored 43/64 against 47/64 for plain directional sensitivity and 43/64 for perturbation magnitude. Clean scored 48/64. Normalization lost both comparisons. BROKEN, BROKEN.
- 121203 (P395, U1) follows 121201. Across 48 distinct task orbits and 1,533 fitted seeds, count predictions beat the fixed Gaussian model on 45 tasks. On 36 sign conflicts, average support was 89.39%. HELD, HELD, HELD.
- 121204 (P396, U1) follows 121203. On 23 eligible disjoint pairs, the observed mean change was 0.45589686435584054 and the count predictor MAE minus zero-change MAE was -0.07908165907504336. HELD, HELD.
- 121301 (P397, U1) follows 121204. On 64 randomly oriented pairs the count signal held, but zero shift beat count MAE in both arms. Weighting beat counts on tanh only. Path norm won on ReLU. HELD, HELD, BROKEN, BROKEN.
- 121302 (P398, U1) follows 121301. On 78 disjoint pairs the activation interaction held (0.04996) and ReLU favored path norm by 0.04067. The tanh gain (0.00929) and policy gain (0.00465) missed their cutoffs. HELD, NEITHER, HELD, NEITHER.
- 121303 (P399, U1) follows 121302. All 142 pairs qualified. With matched starts the interaction was 0.06821, ReLU gained 0.01458 with its matched dictionary, and the W/R policy gained 0.01481 over the best common rule. This repeats the same tasks. HELD, HELD, HELD, HELD.
- 121304 (P400, U1) follows 121303. On 48 five-input pairs, matching the ReLU dictionary beat the tanh dictionary under both optimizers. The activation switch lost to shared box weights in both. The original interaction held under RMSProp only. NEITHER, HELD, HELD, BROKEN, HELD, HELD, HELD, BROKEN.
- 121401 (P401, U1) follows 121304. On 192 fixed completions all 384 counts and masses matched. The 44,334 ordered entries grouped into 2,979 rectangles, with certified rank sum at least 2,772. HELD, HELD, HELD, HELD.
- 121402 (P402, U1) follows 121401. The shared rank is 2,124 versus 2,772 separate. Reweighting preserved rank and all 192 masses. The 23.38% saving missed the 25% criterion. NEITHER, HELD, HELD.
- 121403 (P403, U1) follows 121402. The old panel already spans all 19 invariant right coordinates. On 192 fresh targets from disjoint signed-cube and complement orbits, every mass was exact. Unrestricted rank rose from 2,124 to 3,024. HELD x4.
