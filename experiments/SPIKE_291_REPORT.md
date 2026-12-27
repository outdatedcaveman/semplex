# Spike 291: the exponential codimension law at four inputs and at weight range 2 (follows Spike 290)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in de28c47; verdicts below) · **Follows:** Spike 290 (P465), `research/NETWORK_CODIMENSION.md`.

## Question

Spike 290 found log₃ N_u(f)/u → 2 − w*(f) for [2,1] threshold networks with weights in {−1, 0, 1}, at m = 2, 3. Tasks needing both neurons had counts exactly independent of u. Two predictions of the conjecture can be checked further:

1. **Scale.** At m = 4, with tens of thousands of realisable functions, every w* = 2 task should still have a count *exactly* independent of u. The conjecture for W = 1 says needed neurons absorb no inert weights.
2. **Weight range.** With weights in {−2, …, 2}, the base becomes 2W + 1 = 5: log₅ N_u(f)/u → 2 − w*₂(f).
   - w*₂ is defined with weights in [−2, 2].
   - The carrier lemma now allows boundedly many nonzero inert weights, so w* = 2 counts may grow polynomially, but not exponentially.

## Setup

- Same model and code structure as Spike 290 (`experiments/c/spike291_thresh.c`, adding a weight-range parameter W).
- Hidden thresholds range over [−nW, nW + 1] with n = m + u. The output layer is unchanged: v ∈ {−1, 0, 1}², t₀ ∈ [−2, 3].
- **Part A:** m = 4, W = 1, u = 0…3.
- **Part B:** m = 2, W = 2, u = 0…4.
- w* uses the operative definition (P465): 0 for constants, 1 if one hidden neuron within the weight range computes f, else 2.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H291.1 | At m = 4, W = 1, needed neurons absorb no inert weights | Every w* = 2 function has N₀ = N₁ = N₂ = N₃ | Any w* = 2 function's count changes with u |
| H291.2 | Exponential law at m = 4 | σ = log₃(N₃/N₁)/2 within 0.6 of 2 − w* for every realisable f | Some f off by more than 1 |
| H291.3 | Exponential law at W = 2 | σ₅ = log₅(N₄/N₂)/2 within 0.6 of 2 − w*₂ for every realisable f | Some f off by more than 1 |

Between the bounds is NEITHER. The tolerance is 0.6 rather than Spike 290's 0.5 because U is smaller here (3 and 4), so polynomial factors weigh more.

**What a verdict means.**
- **All hold:** the exponential codimension law holds across input size and weight range, with base 2W + 1. Its W = 1 sharpening, that needed neurons take zero inert weights, holds at scale.
- **H291.1 breaks:** masking does let needed neurons absorb inert weights, and the conjecture's W = 1 form is false.

## Results

Code and data:
- `experiments/c/spike291_thresh.c` with W = 1 reproduces Spike 290's m = 2, u = 2 counts byte-for-byte.
- Raw counts in `experiments/results/spike291_raw/`; `python -m experiments.spike291 analyse` → `experiments/results/spike291.json`.
- Run time: at most 34 s per u for Part A; Part B at u = 4 took about 6 min.

| Part | w* | functions | σ (min–max) | predicted | example counts N_u |
|---|---|---|---|---|---|
| A (m = 4, W = 1) | 0 | 2 | 2.260 | 2 | — |
| A | 1 | 216 | 1.102–1.121 | 1 | — |
| A | 2 | **6,652** | **0.000**: every count constant in u | 0 | — |
| B (m = 2, W = 2) | 0 | 2 | 2.228 | 2 | 1,601,500; 78,127,596; … |
| B | 1 | 12 | 1.217–1.218 | 1 | 14,400; 134,992; 1,074,016; … |
| B | 2 | 2 (XOR, XNOR) | 0.228 | 0 | 400; 784; 1,296; 1,936; 2,704 = **(20 + 8u)²** |

| ID | Verdict | Measured |
|---|---|---|
| H291.1 | **HELD** | 0 of 6,652 two-neuron tasks change count with u |
| H291.2 | **HELD** | largest deviation 0.26 at m = 4 |
| H291.3 | **HELD** | largest deviation 0.23 at W = 2, with base 5 = 2W + 1 |

**What it means.**
- The exponential codimension law holds across input size (m = 2, 3, 4) and weight range (W = 1, 2), with base 2W + 1.
- At W = 1, needed neurons absorb no inert weight in all 6,828 two-neuron tasks checked (Spikes 290 and 291). This is now proved: Theorem 3 in `research/NETWORK_CODIMENSION.md`.
- At W = 2 they absorb boundedly many, and the count becomes an exact polynomial. For XOR it is (20 + 8u)², a perfect square, one factor per needed neuron, as the carrier lemma's margin argument suggests.
