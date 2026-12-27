# Spike 292: does the exponential codimension law hold at width 3? (follows Spikes 290–291 and Theorem 3)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 2ed59bc; verdicts below) · **Follows:** P465, P466, Theorem 3 (P467).

## Question

For [2,1] networks, log₃ N_u(f)/u → 2 − w*(f), and tasks needing both neurons admit no inert weights (Theorem 3, W = 1). The conjecture for width w predicts:
- log₃ N_u(f)/u → w − w*(f);
- in particular, tasks needing all w neurons have counts **exactly independent of u**, i.e. Theorem 3 generalised.

Width 3 is the first test beyond Theorem 3's proven range. At m = 3, XOR₃ (parity) needs all three neurons: in the atlas it has shape (3, 1).

## Setup

- **Network.** [3,1] threshold networks with hidden weights in {−1, 0, 1}, hidden thresholds in [−n, n + 1] (n = m + u), output weights v ∈ {−1, 0, 1}³ and t₀ ∈ [−3, 4].
- **Count.** N_u(f) counts ordered parameter tuples computing f for all inert inputs.
- **Counter.** Exhaustive, in C (`experiments/c/spike292_w3.c`). For each ordered triple of distinct hidden tables (with multiplicities), it computes, for each x, the set of hidden patterns that occur over y. An output gate is valid iff it is constant on each such set.
- **Range.** m = 2 and m = 3, u = 0, 1, 2.
- **w*(f).** 0 for constants; 1 for single ±1 neurons; 2 if realisable by a [2,1] ±1 network (Spike 290's u = 0 counts); 3 otherwise if realisable at width 3.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H292.1 | Generalised Theorem 3: tasks needing all three neurons admit no inert weights | Every w* = 3 function has N₀ = N₁ = N₂ (m = 3) | Any w* = 3 function's count changes with u |
| H292.2 | Exponential law at width 3 | σ = log₃(N₂/N₀)/2 within 0.75 of 3 − w*(f) for every realisable f at m = 2 and m = 3 | Some f off by more than 1.25 |

Between the bounds is NEITHER. The tolerance is wider than in Spikes 290–291 because U = 2 makes the polynomial threshold factors weigh more.

**What a verdict means.**
- **Both hold:** the law and its exact top end extend to width 3, which is evidence for the general-width theorem.
- **H292.1 breaks:** with three neurons, masking lets needed neurons absorb inert weights, and Theorem 3 does not generalise as stated.

## Results

Exhaustive counts with `experiments/c/spike292_w3.c` (56 distinct output gates); m = 3, u = 2 took about 2 min. Raw counts are in `experiments/results/spike292_raw/`; `python -m experiments.spike292 analyse` → `experiments/results/spike292.json`.

| m | w* | functions | σ = log₃(N₂/N₀)/2 (min–max) | predicted |
|---|---|---|---|---|
| 2 | 0 | 2 | 3.692 | 3 |
| 2 | 1 | 12 | 2.382–2.396 | 2 |
| 2 | 2 | 2 | 1.203 | 1 |
| 3 | 0 | 2 | 3.550 | 3 |
| 3 | 1 | 54 | 2.261–2.335 | 2 |
| 3 | 2 | 174 | 1.132–1.164 | 1 |
| 3 | 3 | **26** (XOR₃, XNOR₃ and 24 others) | **0.000**: counts constant, e.g. 672, 672, 672 for parity | 0 |

| ID | Verdict | Measured |
|---|---|---|
| H292.1 | **HELD** | all 26 three-neuron tasks have N₀ = N₁ = N₂ |
| H292.2 | **HELD** | largest deviation 0.692 (constants at m = 2), within the 0.75 bar |

**What it means.** At width 3 the exponential codimension law holds with rate w − w* = 3, 2, 1, 0. Its exact top end holds too: tasks that need every neuron admit no inert weights. This goes beyond Theorem 3, which is proved for width 2. The general-width statement remains a conjecture, now with exact support at widths 2 and 3. The excess over the predicted slope (up to 0.69 at w* = 0) is the polynomial threshold factor at small U.
