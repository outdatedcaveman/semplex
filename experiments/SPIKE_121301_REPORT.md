# Spike 121301. Blind order and the measure on threshold descriptions

Follows: 121204, 155, 166. Exclude every orbit from 121201, 121203 and 121204. Use the same 4-bit admissibility (both completions non-threshold, positive two-gate counts, antipode zero). Include count ties. Take minimum table per coordinate orbit. Group by all four shell sums. NumPy default_rng(121301) shuffles ascending tables in lexicographic shell order, then shuffles adjacent disjoint pairs pooled across groups. Take up to 64. No ranking, ordering or filtering by prediction or outcome. Freeze predictions before learner runs. Algorithmic blinding applies to selection and orientation, not to the analyst.

Compare right minus left frequency of one. Predict using (C) count proportion, (W) weighted proportion, (F) half times sign of C difference, (I) fraction of the six coordinate squares incident at the origin with odd parity among the three visible labels, (P) sigmoid of minimum path cost for zero minus cost for one, (Z) zero shift. W uses exact multiplicities of affine thresholds from five independent uniform integers -3..3 on signed inputs and fair tie-breaking shared across inputs per gate. Give every admissible gate one extra ticket for coverage. Multiply ticket counts for distinct gates with fair AND/OR. P reuses Spike 155 LP, signed inputs in little-endian order, 512 Gaussian directions and all four scales, tanh dictionary for both arms. No temperature fits.

Full batch width 8 as in 121201. Tanh seed 121302 and ReLU seed 121303, 32 starts per table per arm. Same initialization, Adam and 600 steps. ReLU derivative zero at zero. Report only pairs with at least 16 strictly fitting seeds per table in both arms. Below 16 such pairs give NO VERDICT. Use equal pair weights. Report all arms separately, use the worse arm for each hypothesis. No seed-level inference.

H1 mean sign(C) times observed shift >= .05 HELD, <=0 BROKEN. H2 MAE(F) minus MAE(C) >= .02 HELD, <=0 BROKEN. H3 MAE(C) minus MAE(W) >= .01 HELD, <=0 BROKEN. H4 min(MAE(P), MAE(I), MAE(Z)) minus MAE(W) >= .02 HELD, <=0 BROKEN. Otherwise NEITHER. Store raw predictions, fit masks, held logits and observed shifts. Selection covers a finite residual population only.

Pre-outcome implementation note. Spike 155 imports an optional SAT backend through an unrelated dependency. The prediction script inlines its dictionary and LP with the specified little-endian signed grid. The first import stopped before selection. No criteria changed.

Before verdicts, the first training job stopped at ReLU initialization with a missing sqrt import. Tanh fit 4084/4096 before interruption. Only the import was added. Repeat both arms with the committed predictions and original seeds.

## Recorded outcomes

- H121301.1 HELD. signed count effect 0.07588307. Criterion >=0.05 held, <=0 broken.
- H121301.2 HELD. fixed minus count MAE 0.14733431. Criterion >=0.02 held, <=0 broken.
- H121301.3 BROKEN. count minus weighted MAE -0.00220375. Criterion >=0.01 held, <=0 broken.
- H121301.4 BROKEN. best control minus weighted MAE -0.06225235. Criterion >=0.02 held, <=0 broken.

On 64 randomly oriented pairs the count signal held, but zero shift beat count MAE in both arms. Weighting beat counts on tanh only. Path norm won on ReLU. See [the complete comparison](../research/MEASURE-1213.md).
