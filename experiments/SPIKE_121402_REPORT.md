# Spike 121402 • Shared representation under reweighting

Follows: 121401. Compute the exact rational rank of the combined unfolding with columns indexed by the 6,986 right gates and rows indexed by (completion, operation, left gate). Use the same 192 completions and both operations. The ticket vector must be shared on the right. This differs from a direct sum with separate copies of the right gates. Use integer elimination and a second modular or rational verification. No training. Report compression dimensions independently of runtime.

1. Shared rational rank ≤ 75% of 2772 HELD, ≥ 2772 BROKEN, else NEITHER. 2772 is the sum of lower bounds in 121401.
2. Positive ticket reweighting leaves every pivot dimension unchanged, while exact contraction on the common coordinates reproduces all 192 masses. Both conditions required for HELD, otherwise BROKEN. If a modular test is used, pick a prime larger than every ticket.
3. For each of the 384 separate blocks compute rational rank. If the sum equals 2772, HELD. If it exceeds 2772, BROKEN. A lower sum is a verification error, to investigate before a verdict.

The optimality statement applies only to a shared **linear** right encoding that recovers every left response for arbitrary right weights over Q. Nonlinear circuits, a single frozen weight vector and learner generalization are outside scope.

## Recorded outcomes

- H121402.1 NEITHER. Measured 2124/2772 = 0.766234. Criterion <=.75 held, >=1 broken.
- H121402.2 HELD. Measured all pivots preserved and 192/192 masses exact. Criterion both required, else broken.
- H121402.3 HELD. Measured 2772. Criterion 2772 held, >2772 broken.

The shared rank is 2,124 versus 2,772 separate. Reweighting preserved rank and all 192 masses. The 23.38% saving missed the 25% criterion. See [the proof and replay](../research/TENSOR-1214.md).
