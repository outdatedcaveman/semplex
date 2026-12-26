# Spike 121304. Five-input transfer and optimizer sensitivity

Follows: 121303. Test a new dimension on 48 disjoint pairs. Same shell control and missing origin. Use only tasks with both completions depending on every input, antipode zero, both outside the finite dictionary and both expressible by two distinct nonconstant dictionary gates with AND/OR. The dictionary consists of all five-variable affine threshold truth tables from integers -2 to 2 including bias and both tie rules on signed inputs. W gives each such gate one ticket plus its multiplicity. C counts each gate once. Count unordered pairs exhaustively for both completions. These are finite box counts, with no claim about all threshold functions.

Select from a uniform random sample of 600000 ordered gate pairs with fair AND/OR (NumPy default_rng 121304). Retain visible patterns observed with both completions. Shuffle sorted unique tables, deduplicate under input permutations retaining first encounter, group by the five shell sums, pair adjacent entries within sorted groups and shuffle pairs. Use up to 48. No sorting by predictions or learner outputs. I uses ten coordinate squares. P,R are the signed LPs from 121303 using 512 directions in six dimensions, seed 15500 and unchanged scales. Keep F and Z. Commit predictions before training.

One hidden layer of width 8, 32 starts, 600 steps, initialization scaled by inverse square root of fan-in, same weights for all four arms (seed 12130417). Compare original Adam with RMSProp (step .01, decay .99, no momentum or bias correction, epsilon 1e-8 outside square root). Within each optimizer retain joint tanh/ReLU fits per table. Require at least 24 joint starts for both tables of a pair. Include a sensitivity analysis using all starts. No replacements. Fewer than 32 qualifying pairs in an optimizer gives NO VERDICT for that optimizer.

For each optimizer independently, use right minus left changes and MAE over eligible pairs. With t,r for tanh and ReLU, retain the four hypotheses of 121303 unchanged.

1. (t[P]-t[W])-(r[P]-r[W]) >= .04.
2. r[P]-r[R] >= .01.
3. (t[R]-t[P])-(r[R]-r[P]) >= .02.
4. min over seven k of (t[k]+r[k])/2 minus (t[W]+r[R])/2 >= .005.

HELD at or above the bar, BROKEN at or below zero, otherwise NEITHER. Report each arm even if inconclusive. This is transfer across a changed dimension and finite gate family. An optimizer difference on distinct fit subsets cannot identify an optimizer effect.

## Recorded outcomes

- H121304.1 NEITHER. adam activation interaction 0.00555777. Criterion >=0.04 held, <=0 broken.
- H121304.2 HELD. adam ReLU dictionary gain 0.01374604. Criterion >=0.01 held, <=0 broken.
- H121304.3 HELD. adam dictionary interaction 0.02652293. Criterion >=0.02 held, <=0 broken.
- H121304.4 BROKEN. adam policy gain -0.01089819. Criterion >=0.005 held, <=0 broken.
- H121304.5 HELD. rmsprop activation interaction 0.04783181. Criterion >=0.04 held, <=0 broken.
- H121304.6 HELD. rmsprop ReLU dictionary gain 0.01039547. Criterion >=0.01 held, <=0 broken.
- H121304.7 HELD. rmsprop dictionary interaction 0.02080986. Criterion >=0.02 held, <=0 broken.
- H121304.8 BROKEN. rmsprop policy gain -0.00348601. Criterion >=0.005 held, <=0 broken.

On 48 five-input pairs, matching the ReLU dictionary beat the tanh dictionary under both optimizers. The activation switch lost to shared box weights in both. The original interaction held under RMSProp only. See [the complete comparison](../research/MEASURE-1213.md).
