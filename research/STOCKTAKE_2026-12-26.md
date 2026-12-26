# Stock-take, 12–26 December 2026

What Codex, Antigravity and Claude Code produced in Synesism and Semplex since 12 December. This is a plain list from the commit logs and claim registers on Bruno's PC (all branches). It records what each item claims, not how important it is. Mark the items you find substantive; step 3 starts from your marks.

Sources: `git log --all --since=2026-12-12` in both repositories and all worktrees; Semplex `claims/REGISTER.md` on `codex/dec12-semplex` and `claude/practical-shannon-oqg60y`; Egon memories 18385, 18402, 18472, 18923, 18943, 18961, 18988.

## Synesism

### S1. Homotopy groups of spheres (Arrow 2)
- Third stem reduced to one parity obstruction; Whitehead presentation, suspension extension, cone tests; degree-nine obstruction (Codex, 12–14 Dec).
- Clifford periodicity, Snaith KU, π8(S⁵) via EHP, B24 HP² equivalence (M423–M426, 16 Dec).
- Real 8-fold Bott periodicity of Clifford algebras over any ring with ½ (M427).
- π7(S⁴) dichotomy, |HI4(Hopf)| = 1, |HI4([ι4,ι4])| = 2 (M429).
- π8(S⁵) ≅ π7(S⁴)/⟨[ι4,ι4]⟩ exactly; π8(S⁵) ≅ ℤ/24 now depends on one open parity input (M436 Antigravity, M437 Samelson reduction).

### S2. Arithmetic face, places and Frobenius (P-04 reopened 22 Dec)
- Size is the real place; bounded places are the primes; every unbounded place is size (P0Places, P0Archimedean).
- Product formula over ℤ and ℚ⁺, unique factorisation, exact p-adic valuation (M430, M434).
- Frobenius congruence, Fermat over ℤ; Buium p-derivations are Frobenius lifts; δ-constants of ℤ[t] and ℤ[t₁..tₙ] are exactly 0 and signed copies; commuting Frobenii for all primes; ℤ[ℕ^∞] with Frobenius lifts.
- Mason–Stothers (polynomial abc) gcd-free; "adding a one separates exponent vectors"; Wronskian version keeps the algebra but loses the size bound (P0DeltaWronskian).
- Absolute shtuka: principal cost law p^k·n ≤ n′, zero-leg copy equivalence, a pentagonal K₂,₃ non-cut obstruction (M431).

### S3. Tensor and copy geometry (23 Dec)
- The unit tensor is the copy map (P0CopyTensor).
- P0's copy price is a cut metric of placed flattenings (P0PlacedFunctional); a gluing functional beyond flattenings and quantum functionals (P0NonCut).
- Exact cost of tensor powers and two-leg routing rates on all placed tensors (P0AsymptoticRouting, P0RoutingAll).
- Self-reference prices copying between ranks; the price is an endless hierarchy (P0Seed); copy geometry, turn orbits.

### S4. Syntax and type theory (F-08, F-12, P7, P-03)
- Univalent syntax and its model without higher induction-recursion; the code sort as a predicate-defined subuniverse (claude-code, "M436/M437", 21 Dec).
- F-08: the law table and the dependent syntax correspond (both directions, homomorphisms), initial models checked in Agda; strict HIIT model with Kan motives.
- F-12: any number of non-meeting duplicators is strongly normalising; a static criterion implies it; the criterion is incomplete for three duplicators; k copies of ω fail; verdicts change again at pool size 8.
- P7 graded Type:Type: obstructions (M428), coupled core repaired with linear SN (M435), multi-variable linear SN (M439); full SN/consistency still open.
- Claim gate (`claim_check.py`) with sanity witnesses; P0CrossingSigns (signs halve the planar cost of a crossing).

### S5. Set theory and Ultimate L
- P-05 refuted by Poveda's preprint (22 Dec); Option D adopted: ZFC + Weak Vopěnka + Tower-Sealing-compatible large cardinals, with Ultimate HoTT as invariant 2LTT core (M433, Bruno ratified).
- Sequence-HOD paper read; HOD nonselection and generic HOD conditional boundary in Lean (Codex).

### S6. Canon
- Canon v1.3 signed off by Bruno (22 Dec): the One's whole truth, P7's exception, graded identity, two levels.
- "A language that holds its own whole truth"; the priced liar; univalence restores copying, with three separating models.

### S7. P0 observation and trace theory (Codex, 19–26 Dec)
- Exactly when finite observations determine all future distinctions; minimal row presentation of trace tables; universal equality-pattern observer.
- Symmetry kernel of reachable traces; valid sibling orbits; finite intervention closure.
- Finite signature admissibility ⇔ two ancestry readings; arity obstruction; one-way orbit theorem.
- Passive versus active identification in the four-count model; Lean pins; independent 63-module tower replay.

### S8. Physics and literature intake
- Magnetic gauging (H5) and double-copy helicity (H9) modules; Grassmannian YM/gravity correlators into Arrow 3.
- crypto-notes 000139: strict Lean check passed (368/368 modules) and definition audit; literature batches of 16, 23 and 26 Dec.

## Semplex

### X1. Selection law and alignment (Claude Code, 12–19 Dec)
- Margin-flow theory: squared loss freezes β at interpolation; label smoothing caps β (dose–response); subliminal completion 88% vs 51% fresh; edit cost predicts mechanism reuse; distance/time costs uninformative for transformers (broken); directional convergence does not set β (broken).
- Spike 265: prospective alignment held (interaction 0.43). Spike 266: soft Kan extension selects counting (β = 0); neither verdict. Spike 267: intuitive locality alignment broken at n = 16. Spike 268: energy-defined alignment held at n = 16. Spike 269: ReLU sits at the minimising end of its dictionary. Spike 270: AGOP concept energy does not lead alignment (broken). Spike 271: holonomy between learners is curved within architectures.

### X2. Counting, mass and exact rank (Codex, P393–P406)
- Count predictions beat a fixed Gaussian model on 45 of 48 tasks; zero-shift beat count MAE on random pairs; path norm wins for ReLU, weighting for tanh.
- Exact rank certificates on frozen five-bit completions: shared rank 2,124 vs 2,772 separate (23.4% saving, missed the 25% bar); every mass exact on fresh orbits.

### X3. Exact learning dynamics (Codex, P407–P433)
- Fifteen gradient probes recover all 69,710 held-out scores and all ten signed symmetry groups; a three-matrix triple predicts all 256 steps of a two-factor model to 1e-15.
- Dormant features and restoration: exposed networks recover faster after head reset at up to 6,000 steps; two competition predictions refuted.
- Transfer lifetime grows logarithmically in inverse step (proved on paper); sign-change times forecast within 0.008 on six new rates.
- Untied clock: a time change reduces training to one scalar equation (proved on paper); forecasts matched all 80 births/exits and 219 orders.
- Order effects: response signs matched 31/31 and 143/143; one deadline prediction refuted.

### X4. What an observer can identify (Codex, P434–P442)
- Signed pairs reduce exactly to weighted types; the finite count law beats baselines on 512 held-out learners; a bias correction missed its 10% bar (refuted).
- The entire passive input–output function cannot predict one update (proved on paper); one copied update plus three readings identify the minimal partition; with an unknown magnitude three readings fail, and five readings plus one controlled update suffice.

### X5. Tooling and paper trials (Antigravity)
- Verified PB→CNF and fast LRAT in the Lean kernel (xor4 18 s, xor5 37 s); sequential e-process; Kubo–Ando metric; CERP↔Synesism bridge; 13 paper trials closed.

## Bookkeeping found while listing
- Semplex claim IDs P404–P410 are used twice: by Claude Code (Spikes 265–271) and by Codex (Spikes 121404–122121). Memory 18472 asked to start at P404 without reserving a range.
- Synesism M436 and M437 are used twice: by claude-code (univalent syntax, 21 Dec) and by Antigravity (π8(S⁵), 24 Dec).
- Most of this work is committed locally only; Antigravity holds pushes until 1 January (Drive bundles exist).
