# Spike 121302. Does the activation change which description wins?

Follows: 121301. Its tanh MAE was smaller with W than P, whereas ReLU favored P. Test this exploratory split on every remaining pair (indices 64 onward of the same shuffled sequence, no replacements). Exclude all previous task orbits. Freeze predictions first. No temperature fits. Reuse the exact measures, fit filter, scoring, optimizer and architectures from 121301 with fresh seeds 121304 (tanh) and 121305 (ReLU). Under 32 mutually eligible pairs give NO VERDICT on all. Report the original four diagnostics for comparability only.

Let D = MAE(P) minus MAE(W) for each arm. H1 interaction D(tanh) minus D(ReLU) >= .04 HELD, <=0 BROKEN. H2 tanh advantage D(tanh) >= .01 HELD, <=0 BROKEN. H3 ReLU advantage -D(ReLU) >= .03 HELD, <=0 BROKEN. H4 use W on tanh and P on ReLU. The best common rule among C,W,I,P,Z,F by equal-arm MAE minus this policy's equal-arm MAE >= .005 HELD, <=0 BROKEN. Otherwise NEITHER. A positive interaction alone cannot establish a crossover. All conclusions are descriptive for the unused part of this four-bit dictionary.

## Recorded outcomes

- H121302.1 HELD. activation interaction 0.04995735. Criterion >=0.04 held, <=0 broken.
- H121302.2 NEITHER. tanh weighted gain 0.00929095. Criterion >=0.01 held, <=0 broken.
- H121302.3 HELD. ReLU path gain 0.04066640. Criterion >=0.03 held, <=0 broken.
- H121302.4 NEITHER. policy gain 0.00464547. Criterion >=0.005 held, <=0 broken.

On 78 disjoint pairs the activation interaction held (0.04996) and ReLU favored path norm by 0.04067. The tanh gain (0.00929) and policy gain (0.00465) missed their cutoffs. See [the complete comparison](../research/MEASURE-1213.md).
