# Where the theory stands (qualitative assessment)

Updated at the end of each work session. The newest entry is first. Numbers are on the status board (`STATUS.md`).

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
