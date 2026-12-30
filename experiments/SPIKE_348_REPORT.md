# Spike 348: which simplicity do nets' completions follow, threshold cost or 𝔽₂-algebraic simplicity?

**Date:** 2026-12-30 · **Status:** answered (HELD ×3) · **Follows:** Spike 210 (P340: completions follow exp(−β·cost − κ·kernel distance)); the 2026-12-30 reference round (arXiv:2612.05777, `research/references/2026-12-30/2612.05777.md`); proposal (d) in `research/RAZOR_LAW.md`.

**Basin switch** (AGENTS rule 6). Spikes 339–347 worked on the prior-volume razor law. This spike returns to the learner-bias front: which dictionary nets complete in.

## Question

With 12 of 16 inputs seen, the consistent completions of a 4-input Boolean function form a coset g + I(seen), where I(seen) is the vanishing ideal of the seen inputs in the Boolean ring 𝔽₂[x₁…x₄]/(xᵢ² − xᵢ). Weber et al. (2612.05777) read rules and exceptions off this ideal through Gröbner normal forms.

The coset has two natural "simplest" members:
- **Algebraic:** the Gröbner normal form under a degree-compatible order. It is the completion of least ANF degree, then least in the order. Variants: fewest ANF monomials; lowest degree.
- **Threshold:** the minimum threshold-circuit cost of the exhaustive atlas. Spike 210 showed nets sample it with a graded Gibbs law.

Semplex canon says nets' simplicity is threshold-circuit simplicity: weight-space volume. So 𝔽₂-degree should carry little information, even though parity-like structure is exactly where the two measures disagree.

A third candidate is the razor law's own object, the number of essential variables. The law says each extra used input costs prior volume. So, beyond cost, nets should prefer completions that depend on fewer inputs.

## Design

- **Data.** Spike 210's per-task completion counts (`experiments/results/spike210_raw/rows.json`), from Spike 139's tanh nets. No new training.
  - 200 tasks: 100 of cost 3 and 100 of cost 4.
  - 16 consistent completions per task.
  - Only fitted nets count, about 10 per task.
- **Features of each completion g:**
  - C, the atlas cost, and K, the kernel distance (as in Spike 210);
  - deg, the ANF degree;
  - nm, the number of ANF monomials;
  - nv, the number of essential variables;
  - nf, the share of the 24 variable orders under which deglex's Gröbner normal form of the coset is g.
- **Normal form.** The standard monomials are those whose evaluation vector on the seen inputs is not in the span of the vectors of smaller monomials. The normal form is the unique combination of standard monomials agreeing with g on the seen inputs.
  - Tests before registration, on 300 and 400 random cases:
    - the normal form agrees with g on the seen points;
    - it equals g when all 16 points are seen;
    - its ANF degree is never above the minimum degree over the coset.
- **Models** (log-linear over the 16 completions; P ∝ exp(θ·features)):

  | model | features |
  |---|---|
  | M2 | −C |
  | M4 | −C, −K |
  | Adeg | −deg |
  | Anm | −nm |
  | Anf | nf |
  | B | M4 plus −deg, −nm, nf |
  | V | M4 plus −nv |

  - Fitting: exact Newton (`cerp/loglin.py`), on even tasks evaluated on odd tasks and vice versa, then averaged.
  - Metric: held-out log-likelihood per net run (nats), as in Spike 210.
- **Design check before registration** (`check`; it uses no net counts):
  - corr(deg, C) over all 3200 completions is **0.013**;
  - the identity-order normal form is a minimum-cost completion in **56 %** of tasks;
  - the 24 orders give **1.70** distinct normal-form completions per task on average.
  - So the two notions of simplicity are close to orthogonal here, and the test can separate them.

## Hypotheses and kill criteria

Validity condition, fixed now: H348.1 and H348.2 are informative only if the normal form lies in the minimum-cost set in ≤ 90 % of tasks and corr(deg, C) ≤ 0.90. Otherwise they are reported as NEITHER. The check above already satisfies this.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H348.1 | Threshold cost beats every 𝔽₂-simplicity measure on its own | ll(M2) − max(ll(Adeg), ll(Anm), ll(Anf)) ≥ 0.05 nats/run | ≤ 0 |
| H348.2 | 𝔽₂ simplicity adds nothing beyond cost and kernel | ll(B) − ll(M4) ≤ 0.02 | ≥ 0.05 |
| H348.3 | Razor beyond cost: fewer essential variables are preferred | ll(V) − ll(M4) ≥ 0.02 | ≤ 0.005 |

Outcomes between the bounds are NEITHER. Also reported: the hit rates of the normal-form completion and of the minimum-cost set, i.e. the shares of net runs landing on each.

## Results

Run on 2026-12-30, from the commit pre-registering this report (6dae989). Results file: `experiments/results/spike348.json`.

**Held-out log-likelihood per net run (nats):**

| M2 | M4 | Adeg | Anm | Anf | B | V |
|---|---|---|---|---|---|---|
| −2.329 | −2.182 | −2.752 | −2.750 | −2.761 | −2.162 | −2.084 |

For reference, uniform over the 16 completions is −2.773.

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H348.1 | **HELD** | ll(M2) − best 𝔽₂ model = **0.421** | ≥ 0.05 |
| H348.2 | **HELD** (narrowly) | ll(B) − ll(M4) = **0.0195** | ≤ 0.02 |
| H348.3 | **HELD** | ll(V) − ll(M4) = **0.097** | ≥ 0.02 |

**Hit rates.**
- 88.3 % of net runs land on a minimum-cost completion.
- 10.5 % land on the identity-order Gröbner normal form, which is a minimum-cost completion in 56 % of tasks.

**Fitted weights.**
- θ_nv = 3.50 and 2.91 nats per essential variable in the two fitting halves, on top of β_C ≈ 1.6–1.8 and κ ≈ 0.6.
- The 𝔽₂ features alone carry about 0.02 nats/run: θ_deg ≈ 0.33–0.39 on its own, a weak preference for low degree.

## What this means

- **Nets' simplicity is not 𝔽₂-algebraic.**
  - Each 𝔽₂ measure on its own is barely better than uniform (0.01–0.02 nats/run).
  - Threshold cost beats them by 0.42 nats/run, although degree and cost are uncorrelated across completions (r = 0.013).
  - The Gröbner normal form, the natural "simplest" completion of rule-extraction methods such as arXiv:2612.05777, is not what trained nets choose.
- **The razor shows up in completions.**
  - Beyond cost and kernel distance, nets prefer completions that depend on fewer inputs, by about 3 nats per essential variable.
  - This is the largest single gain over Spike 210's two-term law recorded so far: +0.097 nats/run, against +0.147 for adding the kernel term.
  - It is the learner-side counterpart of the razor law: each used input costs prior volume. The threshold-cost dictionary does not fully count that, since a cost-3 circuit can read 2, 3 or 4 inputs.
- **Caveats.**
  - The data are one learner family (Spike 139's tanh nets) at n = 4.
  - H348.2 held by 0.0005 nats; a slightly different learner could tip it to NEITHER.
  - nv and the kernel term are not orthogonal, but the held-out gain is measured with both in the model.

## Next

- Add −nv to the unified law and re-fit Spikes 211 and 214, where a dictionary-specific analogue exists.
- Test whether θ_nv tracks the razor law's prediction under a change of init scale or of weight-decay prior: heavier tails should give a smaller θ_nv.

