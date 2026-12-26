# What "Euclidean geometry in the asymptotic spectrum of tensors" gives semplex

**Source.** OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors*, openai/math release, 24 November 2026, 86 pp. **Read in full** (Parts I–III and references), 2026-12-09.

**Epistemic status.** The paper is AI-generated and has not been refereed. Its existence theorem (Theorem 1.2, flats of every dimension) rests on a long proof by contradiction in Parts II–III (§§7–16). Its companion papers claim results that would each be major breakthroughs: the Exponential Time Hypothesis is false, ω = 9/4, circuit lower bounds for Hamiltonian cycle and the permanent, and an exponential sunflower bound. **Nothing in semplex may rest on this paper.** Below, ⓒ marks the paper's claim, ⓢ a semplex result, and ⊘ an analogy that has not been tested.

## 1. What the paper proves (Part I is self-contained and checkable)

- **Setting.** Strassen's asymptotic spectrum. A *spectral point* F is a real invariant of tensors that cannot increase under local linear maps (restriction), multiplies under ⊗, adds under ⊕, and has F(0) = 0, F(1) = 1. Its *price* is H = c·log₂F. Each index of a tensor is placed at a site in a real Hilbert space.
- ⓒ **Wires measure distance.** A binary wire e₀⊗e₀ + e₁⊗e₁ between sites u and v can be priced at exactly ‖u − v‖, by one assignment for all placements over any field (Theorem 1.1).
- ⓒ **Geometry is forced by the algebra (Part I).**
  - Wire prices satisfy the triangle inequality, because two wires joined at a common end give a wire between their other ends.
  - Geodesics extend exactly (Theorem 3.1).
  - Price is jointly convex in placement (Proposition 3.3), shown with the exterior algebra.
  - A shifted crossing identity gives nonpositive curvature: every complete geodesic spectral space is CAT(0), and every spectral normed plane is Euclidean (Theorem 4.3).
- ⓒ **Mean-width law (Theorem 5.3).** On a Euclidean flat, one q-valued label shared among a set of sites S costs W(S)·log₂q, where W(S) = √(2π)·E max_{s∈S}⟨g,s⟩ is the mean width of the hull of S, normalised so that a segment costs its length. Consequences:
  - A singleton costs 0, and a triangle costs half its perimeter.
  - Three independent wires on the same triangle cost the full perimeter, so **sharing is cheaper than repeating**.
  - Every compatible system gives this value, so the formula is forced.
- ⓒ **Copying bound (Proposition 5.2).** Adding a copy of an existing label at z costs at most (W(S∪{z}) − W(S))·log₂q. A copy inside the hull is free.
- ⓒ **Distance-only invariance (Theorem 1.1(3), §6).** A tensor's price depends on its placement only through the labelled distances. It is a seminorm, and applying a linear contraction at every site can only lower it.
- ⓒ **Why a spectral point and not cut-averaging (§1.1).** Averaging log matrix rank over hyperplane cuts recovers wire length, by the Crofton formula. But cut-averaged metrics are not additive under ⊕, and on wires they give a rescaled Hamming square that violates the four-point inequality (4.5). L¹/cut geometry is strictly weaker than the spectral (Euclidean) geometry.

## 2. Where it touches semplex, by strength

| # | Paper | semplex | Strength | What it gives |
|---|---|---|---|---|
| 1 | Crofton: the measure of hyperplane cuts that split S is proportional to W(S) (§1.1). This is the computable core of the mean-width law | Threshold units and ReLUs *are* hyperplane cuts. The arc-cosine kernel is the probability that a random hyperplane separates two points | **Exact, standard integral geometry**, independent of the paper's unrefereed parts | **A set-level price of a meaning in a representation.** In a random affine threshold layer (directions uniform, offsets uniform over a range containing the states), the expected number of units whose sign varies across a Nerode class is proportional to the mean width of that class's hidden-state hull. This is a pairwise-free, label-free quantity, and it extends P303 from pairs to sets (a segment's mean width is its length). |
| 2 | Contraction can only lower price; price depends only on labelled distances (§6) | ⓢ P303 (Lean): states separated only by depth-k words lie within 2m/(LΛᵏ). ⓢ P299/P300: two nets are aligned from distance matrices alone | ⊘ same *shape* | Both say that a contractive map makes deep distinctions cheap, and that the invariants that matter depend on distances only. The paper's version is set-valued (mean width), which suggests the set-level form of P303 in row 1. |
| 3 | Cut metrics (L¹) violate the four-point inequality, while spectral prices are Euclidean/CAT(0) (§1.1, 4.5) | ⓢ Nerode distance 2^(−depth) is an **ultrametric**. ⓢ Hidden states live in Euclidean space, and k-means works there and fails on deep-Nerode pairs (P307) | ⊘ structural | Interpretability compares two geometries: tree-like (behaviour) and flat (representation). Every finite ultrametric embeds isometrically in ℓ², so the mismatch is not dimensional. It is the *contraction* of row 2. Extraction should therefore work in the behavioural metric and only *read* the Euclidean one, which is what Nerode refinement already does (P307). |
| 4 | CAT(0): unique geodesics and contracting barycentres | ⓢ P321 consensus law (circuit share predicts seed share) and P319 (units shared across seeds) | ⊘ weak | In a CAT(0) space the Fréchet mean of seeds is unique and 1-Lipschitz in its inputs. A consensus representation is well defined if representations live in such a space, but nothing here shows that they do. Not pursued. |
| 5 | Prices lower-bound network size (sum bound, companion circuit papers) | B3 minimality certificates | **Negative check** | The paper's lower bounds are for tensor networks over a field. Rank across a cut is a spectral point, but a *single* threshold gate (e.g. greater-than on 2×(n/2) bits) already has a full-rank communication matrix. So rank or spectral prices **do not** lower-bound threshold-circuit size, and B3 gets nothing directly. Recorded so that this is not re-tried. |

## 3. Proposed test (to be pre-registered as a spike; not run)

**Mean-width certificate for extraction (F1, follows Spikes 180/190).**
- **Quantity.** For each extracted state c of a GRU, compute the mean width W_c of the hull of its hidden states. Use the Gaussian formula with 2,000 directions, in the span of the states.
- **Index.** The *meaning index* is min over pairs c≠c′ of (centroid distance)/(W_c + W_c′).
- **H1.** The index separates exactly extracted machines from inexact ones with AUC ≥ 0.80 on the 32 models of Spike 180.
- **H2.** It adds information beyond the three-resolution certificate: it rescues ≥ 2 of the 3 exact models that the certificate missed (P308), with no new false positive.
- **H3 (Crofton check).** The fraction of 4,096 random affine threshold units whose sign varies within class c correlates with W_c at Spearman ρ ≥ 0.9. This is a sanity check of row 1. Failure means a measurement bug, not a theory failure.
- **Broken.** If H1's AUC is ≤ 0.60, the set-level geometry adds nothing to pairwise distances.

This is cheap (no training) and reuses `S180.machine`, `S181.mach_equiv` and the Spike 180 checkpoints.

## 4. What does not transfer

- The paper's existence argument (Parts II–III) is about tensors over fields: routing, port graphs and tagged permutations. Semplex studies Boolean threshold circuits and learned recurrent maps, which are not tensor networks over a field.
- Nothing in the paper says that learning chooses Euclidean or CAT(0) representations.
- The mean-width law, as a forced value, needs a spectral *flat*. Semplex uses only the Crofton identity behind it, which holds regardless.
