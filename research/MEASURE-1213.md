# Which objects should a theory of learning count?

13 December 2026 • Spikes [121301](../experiments/SPIKE_121301_REPORT.md) and [121302](../experiments/SPIKE_121302_REPORT.md) • U1 remains partial

Changing the activation changed the relative errors of two frozen predictors on fresh pairs. ReLU favored a path-cost predictor. Switching predictors for the two activations saved 0.00465 mean absolute error on the reserved pairs, below the registered 0.005 criterion. For a single predictor on these pairs, use path cost. The direction of the interaction warrants an independent test at a new dimension.

## From structural observations to a test

[The earlier argument](INTERVENTION-1212.md) makes a zero-shift prediction for any fixed radial Gaussian regression kernel with scalar noise and a fully observed complement. Rearranging labels within Hamming shells preserves the prediction at the origin. It can change which gates realize either completion. Here selection and pair orientation ignore the strength and direction of all the competing predictions. The assignment was algorithmically blinded. The analyst could inspect the locked predictions.

Each table has two admissible non-threshold completions, represented by distinct unordered pairs of threshold truth tables with AND or OR. Remove the old task orbits, fix the antipodal label to zero, and retain one table per coordinate orbit. Shuffle within shell profiles and pair adjacent representatives. Discard an unpaired last representative in odd groups. All 142 pairs qualified. Use 64 first and reserve the other 78. Stage two addresses an interaction identified in stage one and uses fresh starts. The reserve uses the same four-bit population, training and dictionary.

| Loss on right minus left shift | 64 tanh | 64 ReLU | 78 tanh | 78 ReLU |
|---|---:|---:|---:|---:|
| C · equal mass per gate pair | .29470 | .20144 | .30896 | .24651 |
| W · finite parameter multiplicity | **.21038** | .20364 | **.23477** | .25195 |
| P · path cost | .22685 | **.14139** | .24406 | **.21128** |
| I · parity of incident squares | .39193 | .27203 | .40961 | .34359 |
| F · count direction with fixed size | .44204 | .40788 | .45385 | .42417 |
| Z · zero shift | .28931 | .16711 | .29873 | .23087 |

MAE gives each pair equal weight. Of 18,176 starts, 18,042 fit every training label. Frequencies condition on those successful fits. The 64-pair fits were 4,084 tanh and 4,047 ReLU. The 78-pair fits were 4,980 and 4,931. The observations are paired tasks. Treating thousands of starts as independent task replicates would understate uncertainty.

In the first run the signed count effect and improvement over a fixed half-step held. The claims of universal weighted improvement over counts and over the controls both broke. Even zero shift beat C on absolute error in every column. The positive direction statistic does not certify calibration.

On the reserved pairs let D be error of P minus error of W. D(tanh) minus D(ReLU) was .04996, above .04. ReLU's gain .04067 cleared .03. The tanh gain .00929 missed .01. The proposed switching gain missed its threshold too. Both are NEITHER. The latter two tests are mathematically dependent when P is the best common rule, since then switching saves exactly half the tanh gain. An exploratory leave-one-pair-out audit put the interaction in [.03788, .05813]. Its sign survived every deletion. Its threshold did not. This range is a sensitivity check, not a confidence interval.

## The measure and an explicit reversal

For a finite set of elementary draws and a deterministic realization map, the conditional probability of a completion is its number of compatible draws divided by the total compatible draws, assuming equally likely draws and a positive denominator. A finite randomized optimizer with fixed seeds similarly induces a distribution by counting the successful seed fibres. The open prediction problem is to compute those weights before training.

For W, draw each gate from tickets. One ticket is supplied for each admissible nonconstant gate, plus one per affine parameter vector in the integer box [−3,3]⁵ and shared tie convention that realizes it. Inputs are signed. Select gates independently and condition on distinct truth tables. Choose AND or OR fairly. For a fixed unordered distinct pair with multiplicities a and b, the two orders give 2ab draws. This common factor cancels after conditioning. Repeated gates would require a different stabilizer. Coordinate permutations preserve the integer box and the signed design. Negating all parameters and reversing the tie convention complements a gate. De Morgan duality then exchanges AND and OR. C and W both respect these symmetries.

Table 2724 was picked after inspection as an illustration. An independent scalar enumeration reproduced exactly four descriptions, all AND. The two rows are gates 2734 and 2735, the columns are 65524 and 65525. Each entry is the number of parameter pairs contributing to that completion.

| | 65524 (8 tickets) | 65525 (29 tickets) |
|---|---:|---:|
| 2734 (5 tickets) | 40 for zero | 145 for zero |
| 2735 (141 tickets) | 1,128 for zero | 4,089 for one |

Uniform gate-pair counting gives 1/4. Parameter counting gives 4,089/5,402 = .75694. The observed frequencies were 31/32 and 24/32. Changing the base ticket count per gate from one to k gives a one-minus-zero mass difference of 2800 − 22k − 2k². It favors one for every integer k from zero through 32, then favors zero from 33 onward. This sensitivity is a concrete prediction about representations, with no claim that the training algorithm samples this box.

The Synesism companion P0LearnerMeasure.agda uses the existing finite-face resolution theorem and free commutative monoid. An additive Nat-valued measure normalized on the empty object and one generator agrees with cardinality globally. The sum over gate fibres is forced once independent ticket counts and the description partition have been fixed. The formal rectangle takes the four multiplicities as data. It does not formalize the enumeration or select the atom space. Deriving that space from optimizer dynamics is the remaining explanatory step.

## Reproduction and limits

The two registration commits were 0436685 and 1e24bb3. Predictions were committed at 7728150 and 23049a9. The missing square-root import for ReLU was corrected at 82d74b3 before verdicts. Use a scratch export that excludes the four new JSON files and keeps all earlier results. Run python -m experiments.spike121301 predict followed by python -m experiments.spike121301 run, then repeat with 121302. Compare with the frozen JSON. The scripts use exclusive creation. Predictions, masks, held logits, losses and shift records are in experiments/results/spike12130*.json. The audit independently recomputed the losses, counts from masks and signs, held-out orbit exclusions, and equality with each prediction commit.

P uses the Spike 155 finite tanh dictionary at 512 directions for both arms. Its LP is exact for that dictionary up to solver tolerances. It is an approximation to unrestricted path norm. Test the interaction against activation-matched dictionaries, identical paired initializations across arms, extra optimizers, and a different dimension. Include fitted and failed runs separately. The present data do not isolate initialization from optimization dynamics.

## Matched starts and dictionaries (121303)

Predictions committed at 2ec02e7 after preregistration d18bf33. The two training loops use the same NumPy generator, seed, shapes, draws and optimizer. Of 9,088 paired starts, 9,068 tanh and 8,998 ReLU fits passed, with 8,979 joint successes. All 142 pairs met the per-table minimum. Mean absolute errors for the right-minus-left change were

| Arm | Count | Box | Incidence | Tanh LP | ReLU LP | Zero | Fixed |
|---|---:|---:|---:|---:|---:|---:|---:|
| tanh | .30139 | .22092 | .39435 | .23597 | .28020 | .30097 | .44364 |
| ReLU | .23220 | .23669 | .30760 | .18353 | .16895 | .19939 | .42292 |

The best shared rule was the tanh LP (.20975). Using box weights on tanh and the ReLU LP on ReLU reduced equal-arm error to .19493. Including failed fits gave gains of .06962, .01414, .05880 and .01453 in hypothesis order. All still clear the four bars. Scoring independently from per-start masks and logits reproduced all 14 MAEs. The same tasks are reused. Calibration, optimizer dependence and transfer to another dimension remain open. The finite dictionary tests a specific predictive rule, with no identification of the training mechanism.

## Five inputs and two optimizers (121304)

Preregistration e163eb1 and prediction freeze 6785638. The 6,986 nonconstant gates from the smaller integer box yielded 319 eligible candidate pairs under the sampling scheme. We took the first 48 shuffled pairs. Independent recounting restricted AND to supersets of each output and OR to subsets. Every count and ticket sum matched for all 192 completions. The coordinate orbits are disjoint and both tables of each pair have the same shell profile.

| Optimizer and activation | Count | Box | Incidence | Tanh LP | ReLU LP | Zero | Fixed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Adam tanh | .30178 | .26715 | .37643 | .30825 | .32103 | .33659 | .40690 |
| Adam ReLU | .18689 | .16372 | .28438 | .19926 | .18551 | .21875 | .42708 |
| RMSProp tanh | .31968 | .26649 | .39857 | .33169 | .34210 | .35872 | .40430 |
| RMSProp ReLU | .19385 | .17817 | .30760 | .19553 | .18514 | .22005 | .43490 |

Adam fit 3,071 tanh and 3,070 ReLU starts out of 3,072, with 3,069 joint successes. RMSProp fit all starts. Every pair qualified in both arms. Independently recomputing from raw held logits and masks reproduced every MAE. All-start scores were unchanged to displayed precision. Training times in order were 40.47, 22.24, 35.74 and 22.48 seconds on this host.

**What transfers?** Changing the dictionary from tanh to ReLU helped predict the ReLU arm with either optimizer. The box rule beat both LPs in all four rows. Switching from the box rule to ReLU LP on ReLU increased equal-arm error by .01090 with Adam and .00349 with RMSProp. This contradicts a general switching advantage. The experiment changed dimension, box width, selection and the ratio of width to task size. A fixed-dictionary comparison is needed to separate these explanations. These results are descriptive for this sample.

## How accurately must we count?

Post hoc sensitivity analysis, no new fits. The question comes from [Tindall et al.](https://arxiv.org/abs/2612.13693). If an approximate partition sum replaces the exact count, how small must its error be for the ranking to survive? Here each completion has a positive integer mass. The calculation applies to arbitrary approximations satisfying the bounds, with no assertion that belief propagation supplies them.

Keep all observations and competing rules fixed. Independently multiply each mass by a factor between 1/k and k. For masses a and b, W = b/(a+b) lies in [b/(a k²+b), b k²/(a+b k²)] after perturbation. Both endpoints are attained. Subtract the left table's upper bound from the right table's lower bound for the smallest shift and reverse for the largest. Absolute error is convex, so take the worse endpoint. Every table occurs once. Thus every worst pair can be realized simultaneously within one arm. The worst mean is continuous and nondecreasing because the allowed boxes nest. Across arms the adversaries may differ.

| Arm | Closest fixed rival | MAE W | MAE rival | W strictly wins through k | Tie or loss possible by k |
|---|---|---:|---:|---:|---:|
| Adam tanh | C | .267151 | .301783 | 1.058985 | 1.058986 |
| Adam ReLU | R | .163718 | .185514 | 1.036803 | 1.036804 |
| RMSProp tanh | C | .266490 | .319678 | 1.091688 | 1.091689 |
| RMSProp ReLU | R | .178166 | .185138 | 1.011633 | 1.011634 |

Run [the certificate](../experiments/mass_budget_121304.py) with Python 3.10+ from any directory. It checks the formula against 16 corners on small cases, reconstructs all 28 scores and brackets each first tie using rational arithmetic. W and C use integer masses and counts. Real-valued competing predictions use the decimal representations of the saved floats. All-start and training uncertainty are outside this calculation. So are constraints coupling errors through a shared gate dictionary.

A common multiplicative error within a table cancels exactly. This suggests approximating the **ratio** directly. On these 96 tables a sufficient condition is absolute log-odds error at most 2 log(1.011633) per table. This is an accuracy target for evaluating a compressed rule, derived on this sample. It is neither a generalization estimate nor evidence that a compressed rule meets it.
