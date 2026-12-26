# Spike 121202. Equal-budget protection on a second model family

Follows: HNG.1 and Spike 264. Prospective small-model transfer of the margin sensitivity rule. Use EleutherAI/pythia-14m at cf967c0a9a04383db6f7b1108d86b2962634b4ac, untuned. Candidate blocks are each layer's MLP output weight only, with equal weight counts. Symmetric int3 per output row as in HNG.1. Retain two blocks at full precision, ranking by mean absolute centered directional margin derivative divided by max(abs(clean margin), 1e-4), epsilon .01. Compare with Frobenius perturbation norm and unnormalised mean absolute directional derivative. Report all-int3 and clean controls. Break ties by earlier layer.

Sealed task generator: for each i from 0 through 79 the prompt is the five ascending decimal integers starting at i separated by single spaces. Compare the next integer with the following integer, each prefixed by one space. Use the first 16 for calibration, last 64 for evaluation. Use the BOS/EOS token prefix. Abort on non-single-token answers. Primary H1: accuracy minus better equal-budget baseline HELD >= .03, BROKEN <= 0. Secondary H2: clean-sign flips minus fewer flips of those baselines HELD <= -.03, BROKEN >= 0. Intermediate outcomes NEITHER. Report baseline accuracy and all choices, including ties. This measures transfer on one correlated sequence family. The Qwen factual test and this transfer have different scales and tasks.

## Recorded outcomes

- H121202.1 BROKEN. accuracy gap -0.06250. Criterion >=0.03 held, <=0 broken.
- H121202.2 BROKEN. flip gap +0.03125. Criterion <=-0.03 held, >=0 broken.

On Pythia-14m, protecting 0 and 5 scored 43/64 against 47/64 for plain directional sensitivity and 43/64 for perturbation magnitude. Clean scored 48/64. Normalization lost both comparisons. Pre-result correction: use the installed Transformers output-embedding accessor. No task or threshold changed.
