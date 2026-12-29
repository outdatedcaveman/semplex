# A common frame for learned features · 157

[Source](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Clauses/Shtukas/Defs.lean#L205-L230)

reference:03065ba63c12c47010362b50ce2737aa7e854f8a5cfac31b0bbdff22a6e8ecb7:0e1abc4f3392a4b10ed7b8b01df46e6684c8d9984da8eb653d363f20d11c55be

## What must change

Do not count successful independent alignment on every triple as evidence for persistence in one representation. In the disjoint-band test from Synesism, the rational lines (1,0), (0,1), (1,1) and (1,2) can be replaced by the same first three and (1,3). All triples admit a linear alignment. Only the zero matrix satisfies all four homogeneous equations together. The result is exact for labeled distinct lines. It is a measurement control only.

## Test for the next training run

1. Predeclare two-dimensional feature channels, four or more matched conditions, checkpoints and seeds. Estimate each response direction on a training split. Keep a separate split for the comparison.
2. Choose three well-separated training anchors. Estimate a single projective transformation from their correspondences, freeze it, then measure angular error modulo sign for every withheld label. Compare with independent per-triple fits and shuffled labels. Disclose any anchor or dimension selection.
3. Check the same result using determinant cross-ratios. Reject nearly coincident anchors before fitting, report excluded windows, and calibrate the error floor by split-half estimates within a single checkpoint. A singular denominator is inconclusive.
4. Report onset and persistence only for windows meeting the prespecified held-out criterion. Keep collapse and disappearance separate. Compare wall time and examples to the same baseline before claiming any training advantage.

Use the neighboring Synesism scripts/band_orbits157.py control before interpreting accuracy. It gives four local successes and a global obstruction. The test does not apply to arbitrary latent dimensions, nonlinear maps or unpaired samples without a new model. The arithmetic source remains under review. No learning run or speedup is claimed.
