# Spike 121303. Matched starts and a ReLU dictionary

Follows: 121301, 121302. Reuse the 64 then 78 pairs in committed order. This is a within-panel robustness test, with no new tasks. Width 8, 600 Adam steps and 32 starts as before, with the identical seed 12130317 in both arms and one batch of 284 tables. Retain only starts fitting every visible label under both activations for each table. Include a pair if both tables have at least 24 such starts. Report failures and unfiltered sensitivity. Fewer than 120 eligible pairs gives NO VERDICT on all.

Keep C,W,I,P,Z,F. Add R from the signed LP of 121302 with the same 512 normalized affine directions and free intercept, ReLU at unit scale (positive homogeneity), no temperature fit. Freeze R before training. Use right minus left as before, MAE over pairs. Let t,r denote the tanh and ReLU MAEs indexed by rule.

1. Interaction (t[P]-t[W])-(r[P]-r[W]) >= .04.
2. Matched ReLU gain r[P]-r[R] >= .01.
3. Matched dictionary interaction (t[R]-t[P])-(r[R]-r[P]) >= .02.
4. Gain of W on tanh and R on ReLU against best common rule among all seven, equal arm weights, >= .005.

HELD at or above each bar, BROKEN at or below zero and NEITHER between. Report all four even if the matched rule fails. No significance or transfer claim.

## Recorded outcomes

- H121303.1 HELD. activation interaction 0.06821310. Criterion >=0.04 held, <=0 broken.
- H121303.2 HELD. ReLU dictionary gain 0.01457707. Criterion >=0.01 held, <=0 broken.
- H121303.3 HELD. dictionary interaction 0.05881576. Criterion >=0.02 held, <=0 broken.
- H121303.4 HELD. policy gain 0.01481235. Criterion >=0.005 held, <=0 broken.

All 142 pairs qualified. With matched starts the interaction was 0.06821, ReLU gained 0.01458 with its matched dictionary, and the W/R policy gained 0.01481 over the best common rule. This repeats the same tasks. See [the complete comparison](../research/MEASURE-1213.md).
