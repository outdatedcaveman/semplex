# A categorical framework for the selection law (2026-12-12)

**Status:** synthesis, with two new predictions tested in Spikes 259–260. Everything here is meant to compute or to predict, not to decorate.

## 1. The energy is a Kan extension (one definition for every architecture)

Work in Lawvere's quantale **V** = ([0, ∞], ≥, +). A V-enriched category is a generalised metric space.

- An architecture A gives a realisation map r_A: Θ_A → F (parameters → functions) and a parameter cost c_A: Θ_A → [0, ∞]. The cost is the functional the training flow actually reduces after interpolation:
  - weight norm for homogeneous nets;
  - sharpness for scale-invariant (layer-normed) nets;
  - state count for recurrent nets.
- The left Kan extension of c_A along r_A, computed in V, is

    (Lan_{r_A} c_A)(f) = inf { c_A(θ) : r_A(θ) = f },

  which is exactly the representation cost (P346–P353 and P365 for MLPs; the sensitivity conjecture of `research/TRANSFORMER_BASIS.md` for transformers).
- **The edit cost (P377)** is the same Kan extension taken in the slice over the pretrained point θ_A, along the restricted map from a neighbourhood of θ_A. Mechanism reuse is a slice construction.
- **Functoriality** gives laws for free. Kan extensions compose along composites Θ₁ → Θ₂ → F, and they are invariant under precomposition with cost-preserving embeddings: adding zero-cost units does not change the infimum. That invariance is the reason β and the energy do not change with width (P351).
- **The law** applies the monoidal map exp(−β·): (V, +) → ([0, 1], ×):

    P(f | data) ∝ exp(−β · Lan_{r_A} c_A (f)), restricted to f consistent with the data.

  This is a [0, 1]-enriched presheaf on functions: the semantic object in Bradley, Terilla & Vlassopoulos's sense (§4).

## 2. Recurrent learners: the final coalgebra

A GRU read as a Mealy machine is a coalgebra X → (2 × X)^Σ. Behavioural equivalence is the kernel of the unique map into the final coalgebra. The minimal (Nerode) automaton is the image of that map, so the GRU energy (P341: Nerode states; P361–P363: description length of the generated word) is the size of the image in the final coalgebra. This is the categorical description-length.

## 3. Transformers: a soft sheaf condition, i.e. an Ising model on the hypercube

- Total variation is the edge-cut energy of the Hamming graph. So P(g) ∝ exp(−β·TV(g)) with the seen cells fixed is a ferromagnetic Ising model with boundary conditions: J_r couplings at Hamming distance r, β ≈ 1.06 per nearest-neighbour edge (P380).
- Read as a sheaf, local sections (labels) should agree across edges, and every disagreement costs β.
- This makes the transformer law local, while the MLP law (circuit / path norm) is non-local.
- **Prediction (Spike 259).** Transformer completions should show the Ising correlation structure: correlations between held cells decay with Hamming distance more steeply than in MLPs, whose non-local energy correlates distant cells.

## 4. Meaning: enriched Yoneda

- Bradley, Terilla & Vlassopoulos (arXiv 2106.07890) model language as a [0, 1]-enriched category: hom = conditional probability of extension. Meaning lives in the enriched copresheaves, via Yoneda.
- In our terms, a learner's completion law exp(−β·E) is exactly such an enriched (pre)sheaf on functions. Attention computes a similarity profile of each token against all others: a finite, learned Yoneda embedding.
- **Semiotic reading:** a sign's meaning is its profile of costs to all other signs; the learner's selection law is that profile turned into probabilities.

## 5. Architectures as algebras

Gavranović et al. (arXiv 2402.15332) treat architectures as algebras for monads in a 2-category of parametric maps: weight tying and recurrence are structure maps. Combined with §1:
- the architecture fixes (r_A, c_A);
- the law is fixed by the Kan extension and exp(−β·).

The refuted weight-tying test (P376) is consistent: tying changed the algebra, but at n = 4 it did not change the infimum.

## 6. What the ARC agents add (arc-agi3-world-models)

- 0SR, a pretrain-free program search, is the law with an explicit Kan extension over programs: the cost is program length and the realisation is execution. It is competitive at near-zero compute.
- Its failures (rules mistaken from HUD animations) are failures of the functor from screens to states, not of the prior. The abstraction functor must be chosen before the Kan extension can act.
- **Proposal (F3 and ARC):** search jointly over abstraction functors and programs, minimising total description length. That is causal abstraction (Rosas, Geiger) with an MDL objective.

## 7. Noise as temperature (Giaffar, …, Szathmáry, PNAS 2026)

Darwinian neurodynamics: replication noise moves a neural population from memory, through evolution (search), to an Eigen error catastrophe. In the law, training noise should act as temperature: β falls with noise, and past a threshold selection collapses because the data are no longer held.

**Prediction (Spike 260).** Gradient noise of temperature T lowers β monotonically, and the fit rate collapses abruptly at an error threshold.

## Results

- §3 Ising locality: NO VERDICT (Spike 259; MLP pairs too few). Exploratory: the transformer distant/near correlation ratio is 0.62, against 1.29 for MLPs.
- §7 noise as temperature: β falls monotonically with gradient-noise temperature (P388), with no sharp error threshold.

## 8. Counting and minimising are one Kan extension in two semirings (integrating Codex's Dec 12–14 work)

Codex's local branch `codex/dec12-semplex` (integrated on 2026-12-16; claims P393–P403, spikes 121201–121403; `research/INTERVENTION-1212.md`, `MEASURE-1213.md`, `TENSOR-1214.md`) studies the measure side.
- A completion's probability is its number of compatible parameter draws (finite multiplicity).
- On fresh pairs, path cost predicts ReLU nets best and parameter multiplicity predicts tanh nets best (P397–P400).
- The exact tensor and rank results (P401–P403) give a minimal shared linear representation of the counts.

Both views are the same construction. Take the soft Kan extension in the semiring ([0, ∞), +, ×):

  P(f) ∝ Σ_{θ ∈ r⁻¹(f)} exp(−β·c(θ)).

- At β = 0 it is pure counting: the volume of the fibre (Codex's W and C measures, Mingard's volume).
- As β → ∞ it tends to the tropical (min, +) Kan extension exp(−β·inf c), the representation cost of §1.

So "count or minimise" is a choice of temperature in one enriched Kan extension. Tanh learners sit nearer the counting end and ReLU learners nearer the minimising end, consistent with P397–P400 and with the activation dependence of β (P351). **Next test:** fit the soft extension with a single β per activation over enumerated descriptions. It should beat both pure counting and pure path cost on Codex's held-out pairs.

**Claim IDs:** Codex used P393–P403. New claims from this session start at P404.

**Result (Spike 266, P404).** Over Codex's two-gate integer descriptions, the soft extension's selected temperature is β = 0 (counting) for both activations, and the minimising end of that family predicts poorly. The interpolation is exact (β = 0 reproduces W bit for bit), but the minimum-cost limit that works for ReLU is the continuous path norm, not integer gate cost. Next: the soft extension over the continuous dictionary, an entropy-regularised version of the path-norm LP.


**Spike 269 (P409), continuous dictionary.** The soft extension over the output weights of a fixed unit dictionary interpolates cone measure (β = 0) and path-norm LP (β → ∞). ReLU learners follow the minimising end of their own dictionary (held-out MAE falling monotonically to 0.161 at β = 4, the best ReLU predictor so far). The continuous tanh dictionary is uninformative at every β. So the semiring interpolation is real, but which *dictionary* is extended matters more than the temperature: continuous path norm for ReLU, discrete gate multiplicity for tanh.
