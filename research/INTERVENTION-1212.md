# A shell-preserving intervention on Boolean completion

## Exact invariant

Fix the missing input at the origin of the four-cube. Write O(y) for the four counts of positive labels on the nonzero Hamming spheres. Two labelings can agree under O and disagree about which positive labels meet the same coordinate. The full indexed diagram retains those incidences.

For any Gaussian regression model with fixed radial covariance, constant prior mean and isotropic positive observation noise, the conditional mean at the origin factors through O. Indeed the covariance matrix on all nonzero inputs commutes with every coordinate permutation. Its vector of covariances with zero is invariant. So is the solution of the regularized linear system, which is unique. Its coefficients are constant on each orbit, exactly a Hamming sphere. The conditional variance is independent of the labels. Any fixed function of this one-dimensional posterior therefore makes the same prediction throughout each fiber of O. This proof applies to all dimensions. It assumes a fully observed complement. A nonlinear likelihood can escape it.

## A finite witness and a numerical prediction

Take the sets of positive inputs A = {4,5,7,8,9,11} and B = {2,3,5,7,8,11}, with the low bit indexing the first coordinate. Swap 4 with 2 and 9 with 3. These are within-shell swaps. Both profiles equal (2,2,2,0). In A, the two positive weight-two inputs each contain one of the positive weight-one inputs. In B, only one does. This incidence count is preserved under coordinate permutations. The diagrams therefore differ even though their shell profiles agree.

Count the fibers of the realization map from unordered pairs of distinct nonconstant threshold gates combined by AND or OR. For A there are 10 descriptions completing the hole with zero and 1 completing it with one. For B the counts are 1 and 3. Equal base mass per description predicts a change in the probability of one of 3/4 − 1/11 = 29/44. A function-level minimum cost rule gives a tie on both. A pre-existing learned distribution need not assign equal mass to the descriptions. On the exploratory 121203 records the frequencies are 2/32 and 31/32. This pair was selected after observation.

## Joint interpretation

The forgetful map erases incidence. Exchanging the labels of two hidden gates is a symmetry, whereas changing incidence is an intervention even if a coarse observer loses the distinction. This gives the strict versus observational distinction a finite interpretation. The construction is also expressible directly in finite combinatorics. A derivation from P0 that forces this observation map, dictionary, or base measure is open. A causal learner supplied with the full indexed labels can use incidence as well.

Spike 121204 holds the whole profile fixed on fresh task pairs, excluding all prior task orbits. Both the treatment and the numerical prediction are chosen from gate counts before training. A win on direction and a loss on magnitude would call for a theory of the measure on descriptions. A failed direction would reject the proposed intervention at the registered threshold. The preregistration and raw records are the source of the verdicts.

## Prospective result and a stress test

All 23 disjoint pairs qualified (1,464 fitting networks of 1,472). The mean observed increase was 0.4559 against a predicted 0.2398. Eighteen pairs moved in the predicted direction. Mean absolute error was 0.4425 against 0.5216 for a zero shift. Both preregistered criteria held. The count law substantially underestimates the mean shift.

Exploratory check after observing the results: always predicting +0.5 once the pairs are oriented by count gives MAE 0.3884. Even assigning every pair the mean predicted shift gives MAE 0.4323. Both beat the individual magnitudes. The rule helped identify a direction on this selected set. Pair-specific calibration remains unsupported. A fair next benchmark must orient the pairs without using the answer, then compete against a directional predictor with a frozen size, incidence, and path norm. No new efficacy score is inferred.

The records retain masks and held logits. The proof of shell invariance uses simultaneous permutation of the observed design, not arbitrary within-shell symmetries of the full kernel matrix. Only the posterior coefficient vector needs to be constant on each shell.
