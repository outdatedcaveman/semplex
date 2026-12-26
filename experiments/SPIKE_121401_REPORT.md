# Spike 121401 • Exact circuit compilation and rank certificates

Follows: 121304. Switch from learner fitting to exact representation complexity. No retraining or task replacement. Include the 192 frozen completions in spike121304_predictions.json. For each, use both AND and OR on distinct ordered nonconstant gates, then divide by two. Use the original integer tickets. This is a compiler test on known targets.

For each operation, form the binary matrix of gate pairs yielding that completion. Count nonzero ordered entries E and distinct nonempty rows D, summed across the two operations and all completions. Compile by indexing forbidden output bits, grouping equal rows, summing ticket mass over each block and contracting with one column sum per row type. D counts rank-one rectangles, not bytes or runtime. Compute GF(2) minor certificates on the unweighted blocks. An odd determinant implies nonzero rational determinant and the ticket scalings are invertible over Q. Keep the two operation tags separate by direct sum. Report total lower rank L, maximum combined lower bound at one completion and distribution of D. No claim about unrestricted algorithms.

1. Every unweighted count and weighted mass reproduced exactly. HELD iff 384 of 384. BROKEN otherwise.
2. E / D ≥ 4 HELD, ≤ 1 BROKEN, otherwise NEITHER.
3. L / D ≥ .8 HELD, < .5 BROKEN, otherwise NEITHER. This tests how close the row grouping is to an optimal rational separated expansion by this specific certificate.
4. Maximum per-completion sum of operation ranks certified ≥ 32 HELD, < 8 BROKEN, otherwise NEITHER.

Before verdict, verify grouped counts against the immutable ledger and independently replay the minor certificates using direct gate truth operations. Any implementation defect invalidates the measurement pending a logged correction. Output is experiments/results/spike121401.json.

## Recorded outcomes

- H121401.1 HELD. Measured 384/384. Criterion 384 held, else broken.
- H121401.2 HELD. Measured 44334/2979 = 14.882175. Criterion >=4 held, <=1 broken.
- H121401.3 HELD. Measured 2772/2979 = 0.930514. Criterion >=.8 held, <.5 broken.
- H121401.4 HELD. Measured 162. Criterion >=32 held, <8 broken.

On 192 fixed completions all 384 counts and masses matched. The 44,334 ordered entries grouped into 2,979 rectangles, with certified rank sum at least 2,772. See [the proof and replay](../research/TENSOR-1214.md).
