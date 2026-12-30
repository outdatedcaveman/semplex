# Next directions (charted 2026-12-30, after Spikes 336–360 and the two reference batches of 2026-12-30)

This chart is a planning document. Every proposal becomes a pre-registered spike, with numeric criteria, before any run (AGENTS rule 1).

## 1. Where things stand

```mermaid
flowchart TB
  subgraph VOL["Prior volume (razor law)"]
    T18["Theorem 18: two exponents p, β<br/>(MDL line β = p)"]
    P19["Prop 19: depth L = tail 2/L"]
    T23["Theorem 23: w* units"]
    T24["Theorems 24, 24b: grid = continuum<br/>at margin M + ½ iff u³ ≪ M²"]
    C24c["Conjecture 24c: asymmetric boxes (open)"]
  end
  subgraph LRN["What trained nets do (n = 4, exact atlas)"]
    P536["P536: network prior predicts<br/>completions best (−1.81)"]
    P537["P537/P541: trained ∝ prior^T · e^(−βC − θ·nv)"]
    P543["P543/P544: θ·nv is a post-fit drift<br/>(81:1 toward fewer inputs)"]
    P545["P545: θ grows with width"]
  end
  subgraph PRAC["Practice"]
    P531["P531/P538: gates or diag-2 + wd ≈ L1-logistic"]
    P546["P546: depth 3 trapped at origin under wd"]
    P533["P533: capped losses weaken the razor"]
  end
  T18 --> P19 --> P531
  T18 --> T23
  T24 --> C24c
  T18 -.-> P536
  P536 --> P537 --> P543 --> P545
  P19 --> P546
```

**Established.**
- **The razor law.** Exponents are confirmed at every tested point up to u = 2^20. There are exact grid–continuum bridges.
- **Trained completions.** Their law is the network prior, tempered (T ≈ 1.2–1.5), times a cost term set at fitting and an essential-variable term created by post-fit drift.

**Open.**
- **The dynamics origin of θ.** Why about 3 nats per essential variable, and why it grows with width.
- **The asymmetric box case** (Conjecture 24c).
- **Generality** beyond n = 4 and one task family.
- **A competing simplicity measure:** code length. This is newly prompted by the second batch of references.

## 2. Proposals, ranked

Ranking = leverage (what it would settle) × feasibility (cost here) × novelty. Rule 6: the top proposal switches fronts. Spikes 352–358 all sat on the selection law.

| Rank | Proposal | Front | What it would settle | Cost | Sources |
|---|---|---|---|---|---|
| **A** | **Code prior vs network prior** | new (description length) | whether trained nets' simplicity is program length or weight volume | low: exact enumeration at n = 4 | beating-neural-nets; Tegmark 2611.31775; P536 |
| **B** | **Inert-weight realignment during post-fit drift** | selection law, mechanism | the dynamics origin of θ·nv; a measurable path to a derivation | low–medium | P543, P544 |
| **C** | **Real stability of the box counts** (Conjecture 24c) | theory | the grid–continuum bridge for all slack bodies, hence the XOR cells of Spike 314 | low (symbolic and numeric), proof uncertain | Theorems 24/24b |
| **D** | **Posterior sampling at depth 3** | razor law vs estimators | whether depth 3's volume advantage appears for the posterior while the wd point estimate is trapped (P546) | medium | P523, P546 |
| **E** | **Indispensable inputs of a completion** | selection law, framing | which seen labels the learner's completion actually depends on: the relative-incompleteness analogue of Theorem 4.6 | low | 2611.32095 |
| **F** | **Ball-unit atlas** | dictionary geometry | whether razor exponents and cost-dictionary findings depend on half-space geometry | medium | 2610.39559 |
| **G** | **n = 5 by sampling** | generality | whether the prior × razor decomposition holds beyond n = 4, without exact costs, using nv and sampled priors | medium–high | P536–P545 |
| **H** | **Lean: Q-Bounds-Sym** (ROADMAP) | formal / tooling | the B₄-symmetry reduction of the `parity4 ≥ 5` enumeration barrier | medium | ROADMAP Q-Bounds-Sym |

### A. Code prior vs network prior (top priority; front switch) — first test done: Spike 361 (P547). The network prior wins by 1.28 nats/run; the formula code prior adds nothing. **Closed by Spike 362 (P549):** a threshold primitive closes 72 % of the gap and sharing helps less; the network prior still wins by 0.36. Open: weighted threshold grammars, n = 5.

- **Language.** Two fixed tiny languages, giving two measures:
  - **(a) And/Or/Not formulas** over x₁…x₄ and constants, with K(f) = the minimal formula size. Exact formula sizes are partly in the Copy-Frobenius programme.
  - **(b) An MLISP-style stack language**, enumerated up to length ℓ. Here P_code(f) is the share of programs of length ≤ ℓ that compute f: the Solomonoff-style count, not only the shortest program.
- **Test.** On Spike 139/348's 200 tasks, compare these predictors of trained nets' completions:
  - the plug-in P_code;
  - P_code tempered;
  - the network prior (P536, −1.81 nats/run);
  - the fitted law.
- **Pre-registration sketch.**
  - H.A1: the network prior beats the code prior by ≥ 0.05 nats/run. That would mean nets' simplicity is weight volume, not program length.
  - H.A2: the code prior beats uniform by ≥ 0.3. Simplicity measures agree broadly.
  - H.A3: adding log P_code to the TV law (P537) gains ≥ 0.02. That would mean program length carries information beyond the network prior.
  - Kill: if K(f) correlates with threshold cost at r > 0.95 over completions, the test cannot separate them.

### B. Inert-weight realignment

- **Measurement.** Train as in Spike 358, recording per-unit first-layer weights. For each net, track the norm of the weights on inputs that a completion stops depending on.
- **Prediction (P544 mechanism).** The 81:1 nv-down moves coincide with those weights decaying relative to the data-supported ones. The rate should scale with the CE margin growth on the seen inputs.
- **Output.** A candidate formula for θ(t) from the margin dynamics.
- **Done: Spike 363 (P550), HELD ×3.** Drops are relative decay (94 %), tracking margin growth (ρ 0.56); candidate law share ∝ t^(−0.13), to be tested.

### C. Real stability of the box counts

- **Question.** Is the bivariate count C_{p,n}(u) in (p, n) a real-stable polynomial, or does it have a half-plane property after the shift p, n ↦ p + ½, n + ½?
- **Why it matters.** Real stability (Borcea–Brändén) would give the asymmetric lower bound by a two-variable version of the Theorem 24 argument.
- **First step.** Numerically test stability: no zeros with both Im p > 0 and Im n > 0, for u ≤ 8.
- **Done 2026-12-30: Theorem 24c (P551).** Real stability fails (the diagonal has non-real zeros), but the shifted count has no zeros with Re p, Re n > −½ for u ≤ 8. It also obeys a two-parameter three-term recurrence, so on every ray its zeros lie on the imaginary axis. This proves the asymmetric half-shift bounds (`research/RAZOR_LAW.md`).

### D. Posterior sampling at depth 3

- **Method.** Langevin sampling of the diagonal depth-3 posterior with a Gaussian factor prior, on Spike 347's datasets.
- **Prediction.** The posterior mean places less weight on noise than depth 2, as Spike 341 found Bayesianly on one dataset, while the weight-decay point estimate stays trapped.

### E. Indispensable inputs of a completion

- **Measurement.** For each task and each seen input i, flip its label, retrain, and record whether the completion on the unseen inputs changes. The indispensable set is the set of i where it changes.
- **Prediction.** Indispensable inputs concentrate on the variables the completion depends on (nv). This would give an operational meaning to "relative incompleteness resolved by the prior".

### F, G, H

These are lower priority in this round. F and G are generality checks; H is a formal-methods basin switch for later.

## 3. Housekeeping carried forward

- **Reference receipts** for both 2026-12-30 batches. These are blocked on vault ingestion of cloud-session prompts (blackboard #632, #638), and may be resolved now that cloud user prompts are recorded as activity.
- **Retry the blocked sources** from the PC browser, without any bypass.
- **Spike 354's report** carries an appended correction on the laziness direction. P542 is corrected by P546.
