# The Occam Correspondence: a second, bolder round of the Copy-Frobenius Programme

**Date:** 2026-12-26 · **Status:** speculative programme. Bruno asked for "even bolder and more ambitious". Written after eight first tests (Spikes 274–281). **Nothing here is established unless it is cited as a measured result.** None of it is in `claims/REGISTER.md`. Every assertion names its first kill test.

---

## 0. What the first round established

These are measured results, not conjectures.

| Result | Spike | Claim |
|---|---|---|
| Program counts are polynomials in the number of inert variables u, with degree exactly s − 1 − L(f): complexity is codimension, exactly, at finite size | 274, 278 | P445, P449 |
| Those polynomials have non-negative coefficients in u and are log-concave | 274, 278 | P445, P449 |
| They are **not** real-rooted: no Riemann hypothesis in the naive form | 279 | P450 |
| For reduced-rank regression, the finite-field, p-adic and real exponents are one invariant (2λ = codimension) | 276 | P447, with Treisman 2026 |
| The decomposition variety of 2×2 matrix multiplication has polynomial count q³(q² − 1)³/6 | 277 | P448 |
| The topology of a minimal network's solution set mostly counts gate types (AND-type versus OR-type), not circuits | 275, 280 | P446, P451 |
| Gradient descent climbs the codimension ladder: plateau costs never decrease in 98% of 618 runs | 281 | P452 |

Two features stand out:
- the count is a polynomial in the inert variable with non-negative coefficients;
- training moves upward through strata of increasing codimension.

The second round builds on both.

---

## 1. The assertion

> **A single object, the Occam motive of a task, is seen from two sides.**
>
> **The counting side ("Galois").** Its point counts are the numbers of programs. They form a mixed-Tate polynomial in one Lefschetz class: one inert, copied-but-unused resource. The degree is the complexity, and the coefficients are the cells.
>
> **The dynamical side ("automorphic").** Its strata are the plateaus that learning visits. Their order is the order of codimension, and the time spent between them is the exponential of a codimension gap.
>
> **The two sides match exactly**, in the way the Langlands programme matches Galois representations with automorphic forms. The matching is the explanation of why learning works. Learners are automorphic objects; programs are Galois objects; Occam's razor is the reciprocity law.

---

## 2. The assertions (OC1–OC9)

### OC1. The mixed-Tate thesis
- **Statement.** In every model of computation, every program count is a polynomial in the Lefschetz class L (one inert variable) with non-negative integer coefficients.
  - Computation has no "elliptic" or "higher-genus" part. Its motives are built from points and lines alone.
  - The degree is the codimension, i.e. the complexity.
- **Already seen.** Formulas at m = 2, 3 (P445, P449) and the ⟨2,2,2⟩ decomposition variety (P448).
- **Kill test.** Find a model whose counts are not polynomial in the inert resource. Candidates:
  - tensor decompositions with twisted forms at q = 4, 5;
  - circuits with XOR gates over F_2, where cancellation could produce quasi-polynomial counts.

### OC2. The reciprocity law: plateau times are Arrhenius in codimension
- **Statement.** In gradient descent from small initialisation, the time spent on a plateau before jumping to the next stratum scales like exp(α · Δcodim), with α universal for the architecture.
  - The counting measure says the next stratum's volume is q^{−Δcodim}.
  - The dynamics must find that volume.
  - The plateau ladder is the counting polynomial read in time.
- **Kill test.** Spike 281's frozen trajectories, if a pre-registered regression of log plateau duration on cost gap explains less than half the variance.

### OC3. The local learning coefficient is circuit complexity
- **Statement.** For networks of a fixed architecture, the local learning coefficient λ̂ at a solution computing f is an affine function of f's minimal circuit cost, λ̂ = a·cost(f) + b, with a, b depending only on the architecture.
  - Singular learning theory would then become a complexity meter: circuit complexity measured by sampling.
- **Already seen.** For reduced-rank regression 2λ is a codimension (Treisman; P447). In formulas the codimension is L + 1 (P445).
- **Kill test.** SGLD estimates of λ̂ on the n = 4 atlas tasks of cost 1, 3 and 4. Spearman ρ(λ̂, cost) < 0.6 kills it.

### OC4. A Lee–Yang theorem for programs
- **Statement.** Real-rootedness fails (P450), but log-concavity holds. The zeros of P_{s,f}(u) lie in a fixed sector around the negative real axis, the same sector for every task and every size: a Lee–Yang-type zero-free region.
  - As s → ∞ the zeros approach the positive real axis only at a critical fugacity u_c, and learning phase transitions such as grokking are those pinchings.
- **Kill test.** On the Spike 274/278 polynomials:
  - the maximum zero argument |arg z| should be bounded away from 0 uniformly in s;
  - the bound should not depend on f.

### OC5. Universality of the Occam slope
- **Statement.** In any input–output map in physics, biology or computation, measure complexity as codimension. Then the probability of an output falls by exactly one factor of the resource size per unit of codimension. Dingle–Camargo–Louis's slope a in P(x) ≲ 2^{−aK̃(x) − b} is then 1 in the right units, universally.
- **Already seen.** Kozik's exponent L + 1, exact at finite size (P445, P449).
- **Kill test.** On the semplex atlas, the counting measure of networks with q inert inputs. The slope of log P(f) against cost per unit log q must be one universal number across widths.

### OC6. Complexity reciprocity across models
- **Statement.** The complexities of one task in different models (formula leaves L, threshold-circuit neurons, 2λ of a network) are "local components" of one height, related by fixed affine laws. For example, at n = 3, threshold cost is an affine function of L + 1 on each NPN orbit type.
- **Kill test.** Compare formula L (Spike 278) with the n = 3 threshold atlas (`atlas/PERIODIC_TABLE_n3.md`) for all 14 NPN classes. Kill if no affine law with at most 2 parameters fits ≥ 12 of the 14 classes.

### OC7. Gate types are the topology
- **Statement.** At minimal width, the connected components of a network's solution set are classified by gate types: AND-like versus OR-like composition, already 83% exact in P451. Beyond minimal width, components merge in a fixed order given by the gate-type lattice. The topology of learning is the Boolean lattice of compositions.
- **Kill test.** Width-3 first layers on cost-4 classes. Kill if components do not decrease monotonically toward 1 as width grows.

### OC8. The Occam motive of the One (Synesism)
- **Statement.**
  - The Grothendieck ring of computation is generated by two classes: the point (the One) and L (one inert copy of the One).
  - Partition (⊕) and conjoinment (⊗) are its only operations.
  - "Everything is One" becomes: *every computational object is a polynomial in the One's own copy, and its complexity is how far that polynomial reaches from the One*.
- **Kill test.** It falls with OC1.

### OC9. Lower bounds as positivity (stated carefully)
- **Statement.** If OC1–OC3 hold, a lower bound C(f) > s is the statement that a mixed-Tate count has degree below s − 1 − (cost). Proving lower bounds then becomes proving positivity and vanishing for cell decompositions. That is a combinatorial-geometric problem of the kind Huh's theory solved for matroids.
  - No claim is made that this resolves any open separation of complexity classes.
  - It names a route.
- **Kill test.** None directly. It is a corollary programme.

---

## 3. What it would open

1. **Reciprocity of learning.** A dictionary between training dynamics (stages, plateau times) and counting (codimension, cells).
2. **Complexity meters.** Circuit complexity measured by sampling the learning coefficient (OC3).
3. **Lee–Yang theory of computation.** Zeros of program counts and the phase transitions of learning (OC4).
4. **A universal Occam constant.** One slope for simplicity bias across physics, biology and computation (OC5).
5. **Mixed-Tate complexity theory.** All computational counts as cell decompositions; lower bounds as positivity (OC1, OC9).

## 4. Honest status

- OC1's evidence is three models, all small.
- OC2, OC3, OC4, OC6 and OC7 are untested; each has a cheap first test on data already in this repository.
- The Langlands language is an analogy that organises the tests. No functoriality or L-functions have been constructed.
- The first round's lesson: several pre-registered tests were weaker than they looked.
  - H274.2 was vacuous by symmetry.
  - The κ/β test could not fail.
  - Every test in this round therefore names what would make it fail.

## 5. First moves (cheapest first)

1. **OC2:** regress plateau durations on cost gaps in Spike 281's frozen trajectories.
2. **OC6:** compare formula L at m = 3 with the n = 3 threshold atlas.
3. **OC4:** the zero sectors of all Spike 274/278 polynomials as s grows.
4. **OC3:** SGLD learning-coefficient estimates on atlas tasks of cost 1, 3 and 4.

---

## 6. First results (Spikes 282–286, 27 Dec 2026)

| Assertion | Spike | Verdicts | Outcome |
|---|---|---|---|
| OC1 mixed-Tate thesis, kill test with XOR cancellation | 286 (P457) | 2 HELD | Survives. AND/XOR counts are non-negative (72/72) and log-concave (51/51); the codimension law holds for non-constant functions |
| OC4 zero location | 284 (P455) | 1 HELD, 1 NEITHER | **All 538 program counts are Hurwitz-stable with margin**: every zero has Re ≤ −1.196. Zeros drift slowly toward the positive axis with size |
| OC2 Arrhenius plateau law | 282 (P453) | 1 BROKEN, 1 NEITHER | Refuted: the codimension gap explains 9% of log plateau time |
| OC6 affine reciprocity across models | 283 (P454) | 2 NEITHER | Unsupported: formula size and threshold cost agree in order (ρ = 0.73), not affinely (6/12) |
| OC3 learning coefficient as complexity meter | 285 (P456) | 1 BROKEN, 1 NEITHER | Refuted as a meter (ρ = 0.44). It separates threshold functions from the rest, and is confounded by training depth |

**What survives, stated as sharply as the data allow.**
- The counting side of the Occam Correspondence is now a robust phenomenon. In two gate bases, at m = 2 and 3 and every size up to 7, program counts are polynomials in the inert variable that:
  1. have non-negative coefficients;
  2. are log-concave;
  3. are Hurwitz-stable with a margin;
  4. have degree exactly equal to the codimension.

  Properties 2 and 3 together are the signature of a stability structure, of the kind that half-plane-property or Lorentzian polynomials (Brändén–Huh) carry. Such a structure would *explain* the counting law rather than observe it.
- The dynamical side fails in its quantitative forms:
  - plateau times do not encode codimension;
  - the learning coefficient does not meter circuit cost;
  - complexities in different models are not affinely related.

  What remains on that side is qualitative: networks climb the ladder in order (P452), and topology tracks gate types (P451).
- So the "correspondence" is, for now, one-sided. The Galois/counting side has structure, while the automorphic/dynamical side has order but no matching numbers.

**The bold next conjecture this suggests (OC10).** The multivariate program count is a stable polynomial, with one variable per inert variable and one for size. Stability is what forces log-concavity, the zero-free half-plane and the exact codimension degree at once.
- The first test is the half-plane property of the bivariate count in (u, t).
- A proof would give the first theorem of the programme rather than another measurement.
