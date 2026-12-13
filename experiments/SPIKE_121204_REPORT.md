# Spike 121204. A shell-preserving intervention

Follows: 121203. Exploratory tables 2992 and 2476 motivated this test. Both have shell counts (2,2,2,0) with opposite majority predictions. Exclude all coordinate-permutation and output-complement orbits used in either 121201 or 121203.

Use all remaining orbit representatives with a two-two first shell, both counts positive and unequal. Normalize outputs so the antipode is zero and group by the four shell sums. Within each group pair the lowest with the highest count proportion, working inwards while the two strictly straddle one half. Sort ties by table. Use up to 48 pairs by descending predicted difference, breaking ties by ordered table pair. The intervention edits the seen labels of the lower table to the higher while holding the hole fixed. Within-shell label swaps suffice. Precompute from gate counts before training. Invariant GP predicts zero change by equivariance of its posterior mean and variance under input permutations fixing the hole and linearity of its mean in the labels.

32 fresh independent seeds per table using Spike 121201's shared learner with seed 121204. Retain pairs with >=16 perfect fits on both sides. Below six retained pairs give NO VERDICT. H1: mean observed increase in frequency of one, HELD >= .15, BROKEN <= 0. H2: mean absolute error of the predicted difference minus MAE of zero change, HELD <= -.03, BROKEN >= 0. NEITHER between. Require GP difference below 1e-10. Save tables, predictions, fit masks and outcomes. A graph-aware predictor can distinguish these tasks. This tests the shell restriction and count law only.

## Recorded outcomes

- H121204.1 HELD. change 0.45589686435584054. Criterion >=0.15 held, <=0 broken, >=6 pairs.
- H121204.2 HELD. MAE gap -0.07908165907504336. Criterion <=-0.03 held, >=0 broken, >=6 pairs.

On 23 eligible disjoint pairs, the observed mean change was 0.45589686435584054 and the count predictor MAE minus zero-change MAE was -0.07908165907504336.
