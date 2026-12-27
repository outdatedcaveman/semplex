# Spike 295: is the inert-support bound independent of the number of inputs? (theory-first test of Theorem 4′; follows Spike 294)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 54a8a76; verdicts below) · **Follows:** Spike 294 (P472), Theorem 4 (P469).

## Question

Spike 294 found the worst minimum inert support M = 1 at W = 1, m = 2, below Theorem 4's bound 2mW − 1 = 3. This refuted the pre-registered tightness hypothesis H294.3.

**Theorem 4′** (proved on paper, `research/NETWORK_CODIMENSION.md`) explains it. In Theorem 4's proof, x₀ ∉ P can be taken adjacent to some x₁ ∈ P. That exists because f is non-constant on the cube. Then e_i ≤ a_i·x₁ − a_i·x₀ = ±a_ij ≤ W. Hence, for every m:
- (a′) a neuron the output reads alone has ‖b‖₁ ≤ W − 1 (b = 0 at W = 1: the carrier lemma, now for every W);
- (b′) min(|supp b₁|, |supp b₂|) ≤ 2W − 1.

This spike tests the m-independence where the old and new bounds differ, and whether (b′) is attained at m ≥ 2.

## Setup

Identical to Spike 294 (neuron enumeration, tables, worst-case maxima, AND-closure). The functions are imported unchanged from the frozen `experiments/spike294.py`; only the configurations and bounds change.

| config | W | m | u | old bound (b) | new bound (b′) | old (a) | new (a′) |
|---|---|---|---|---|---|---|---|
| D | 1 | 3 | 1…5 | 5 | 1 | 2 | 0 |
| E | 2 | 2 | 1…4 | 7 | 3 | 3 | 1 |

Cut rule as in Spike 294: a configuration taking over 30 min at some u is cut at the largest completed u, and the cut is recorded.
Script: `python -m experiments.spike295 run` → `experiments/results/spike295.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H295.1 | Theorem 4′(b′): M ≤ 2W − 1 for every m | M ≤ 2W − 1 in D and E at every u | any valid pair with min support ≥ 2W |
| H295.2 | Theorem 4′(a′): a lifted non-constant neuron has ‖b‖₁ ≤ W − 1 | no violation | any violation |
| H295.3 | (b′) is attained at m = 2, W = 2 | E at u = 4: M = 3 | M ≤ 1 |

H295.3 with M = 2 is NEITHER.

**What a verdict means.**
- H295.1 or H295.2 broken: Theorem 4′ is wrong. P469's sharpening is withdrawn.
- H295.3 held: 2W − 1 is the exact worst case for every m tested.

## Results

`python -m experiments.spike295 run` → `experiments/results/spike295.json` (about 30 s in all; no cuts; 3.1·10⁹ table pairs).

| config | W | m | u | max ‖b‖₁ lifted (new / old bound) | M (new / old bound) |
|---|---|---|---|---|---|
| D | 1 | 3 | 1…5 | 0 (0 / 2) | 1 at every u (1 / 5) |
| E | 2 | 2 | 1…4 | 1 (1 / 3) | 1, 2, 3, 3 (3 / 7) |

| ID | Verdict | Measured |
|---|---|---|
| H295.1 | **HELD** | M ≤ 2W − 1 in D and E at every u |
| H295.2 | **HELD** | max lifted ‖b‖₁ = W − 1 exactly (0 at W = 1, 1 at W = 2) |
| H295.3 | **HELD** | E, u = 4: M = 3 = 2W − 1 |

**What it means.**
- Theorem 4′'s bounds do not depend on the number of relevant inputs, and they are exact. With Spikes 294–295, both bounds are attained at m = 1 (W = 1, 2) and at m = 2 (W = 1 via M = 1; W = 2 via M = 3, ‖b‖₁ = 1); at m = 3, W = 1, M = 1.
- The refuted H294.3 is fully explained: the old bound 2mW − 1 came from a slack choice of x₀ in the proof, not from the networks.
- This was a theory-first prediction made before the run (commit 54a8a76), and all three criteria held.
