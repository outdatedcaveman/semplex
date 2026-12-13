# Spike 121201. Do tied minimum costs conceal a multiplicity preference?

Follows: 139, 210, 261, 264. Registered before outcomes. Independent numbering for a concurrent branch.

On the four-cube, form a finite dictionary from distinct nonconstant linear threshold truth tables. Each description is a gate AND or OR applied to an unordered pair of distinct tables. Retain only outputs that are not single thresholds. Complementing a gate with a compensating negation is excluded by using positive input gates and canonical functions. Different intermediate truth tables define different mechanisms in this dictionary. Every description costs two, so beta cancels for any fixed temperature. Enumerate exactly and verify the threshold census of 1882 including constants. Swapping hidden labels must leave counts unchanged.

Hold input zero out. Among pairs of completions with both counts positive and neither a threshold, select 48 largest count ratios, breaking ties by ascending unsigned table with bit zero cleared. Remove output-complement duplicates by keeping the smaller cleared table. Predict the missing bit by (1) count proportion, (2) 1/2, (3) zero-mean Gaussian process sign probability with exp(-Hamming distance) covariance, ridge 0.01 and observed +/-1 values. No refitting. Train 32 independent width-8 tanh MLPs per task, standard normal weights divided by sqrt(fan-in), zero initial biases, full-batch Adam 0.03 for 600 steps on logistic loss, seed 121201. Score only runs fitting all 15 labels. No verdict if fewer than 40 tasks have at least 16 fitted seeds. Use all tasks with at least 16 fits equally. Save per-task counts, observed frequencies, three probabilities and natural log scores.

H1 and H2. Mean log score of counts minus uniform and minus GP, respectively. Each HELD at >=0.02 nats, BROKEN at <=0, NEITHER between. The estimand is the two-gate dictionary on selected tasks. It does not identify the base measure induced by SGD or transfer to arbitrary dictionaries.

## Recorded outcomes

- H121201.1 HELD. log gain vs uniform +0.686809 nats. Criterion >=0.02 held, <=0 broken.
- H121201.2 HELD. log gain vs GP +0.066097 nats. Criterion >=0.02 held, <=0 broken.

All 1,536 fitted seeds agreed with the count winner, but every first shell was unanimous. Seven symmetry classes motivate a stricter test. Pre-result correction: unpack the atlas dictionary and bound. Shared-runner refactoring reproduced the original result byte for byte.
