# Which comparisons can training afford?

Semplex • experiment 159 • 29 December 2026 • Empirical and finite tests

**Decision.** Use compact comparisons for full squared Gram objectives with few contexts. Keep the dense oracle on small fixtures. Preserve row alignment and do not silently collapse contexts. The reason to change the implementation is wall time at fixed predictions. No change in model quality follows from faster algebra.

## What transferred

The [GLn source](https://github.com/constantterm/gln) compares normalized representatives on a fixed carrier using self terms and a mixed pairing. See the pinned State.Basic and State.Rank notes in Synesism, hott-ultimate/literature/SHTUKA-158.md. The transferable question is which comparisons survive compression. This experiment uses real matrices and finite labels. The connection is motivational. It establishes no interpretation of an arithmetic ultralimit, no construction of an absolute shtuka, and no derivation from P0.

reference:03065ba63c12c47010362b50ce2737aa7e854f8a5cfac31b0bbdff22a6e8ecb7:e016c4e6c7aeb8743d70e68d898f46ba2e8da9db5f2f23f52225eb12782518b5

The arithmetic reduction example motivates a control on retaining comparison maps. See also the p. 22 handoff in SHTUKA-158. Both primary sources are under partial review. [Kornblith et al., ICML 2019](https://proceedings.mlr.press/v97/kornblith19a.html) is prior art for representation comparison. This is uncentered squared discrepancy and a training gradient. Feature and Gram duality are established algebra. No priority claim for the weighted extension.

## Exact scope of the implementations

Write Z for learned rows, T for target rows and c(i) for the fixed context of row i. Both use the same order. Put E = ZZ^T - TT^T. The dense loss sums W[c(i),c(j)] E[i,j]^2 over ordered pairs including the diagonal, divided by 4n^2. W is a fixed nonnegative symmetric k by k matrix. The dense gradient is (expanded W elementwise times E) Z / n^2.

The folded code accumulates S_a = Z_a^T Z_a, M_a = T_a^T Z_a and R_a = T_a^T T_a within each context. For an array H write B_a(H) = sum_b W[a,b] H_b. Its loss numerator is the sum over a of

    <S_a,B_a(S)> + <R_a,B_a(R)> - 2 <M_a,B_a(M)> .

Its output gradient in block a is (Z_a B_a(S) - T_a B_a(M)) / n^2. These are the ordered-pair expansion and its derivative with the summations regrouped. With largest width d, pair computation uses order n d^2 + k^2 d^2 arithmetic and k d^2 + k^2 summary storage beyond the rows. Dense pair matrices have n^2 entries each. Peak process memory was not measured. Benefits can vanish with many contexts, wide representations or small batches. Cancellation near exact fits merits a high-precision check before using reduced precision.

**Failure and repair.** Permuting target rows can leave both separate second moments unchanged yet change the loss. Even keeping a single mixed moment fails for arbitrary weights. In the three-row example the unweighted value differs from the off-diagonal value by 1/18. The four-context implementation keeps exactly the context-specific terms. It refuses asymmetric and negative weights. The experiment uses a fixed interleaved partition, unrelated to labels. No advantage follows for an arbitrary per-pair mask or for a softmax denominator.

## Observations and controls

Three matched initializations (11, 23, 37), 60 full-batch gradient steps, 64-32-10 tanh net, label indicator targets, learning rate 0.65. The training split has 1,200 examples from sklearn digits with stratified seed 159. The training mean centers both splits. Nearest centroids use training labels only. The same 597 held-out examples are reused, so the second test is exploratory. Logged in Mind activities 6846019 and 6846061 before their respective runs.

| Mask | Dense seconds by seed | Folded seconds by seed | Median paired ratio | Correct by seed out of 597 |
| --- | --- | --- | --- | --- |
| All pairs | 1.869, 1.826, 1.813 | 0.213, 0.192, 0.190 | 9.49x | 472, 491, 466 |
| Four contexts | 2.609, 2.750, 2.853 | 0.214, 0.230, 0.222 | 12.21x | 437, 461, 452 |

Across both tasks the largest final parameter discrepancy was 5.56e-17 or smaller. Zero held-out disagreements within either task. The initialization baseline had 394, 410, 406 correct. The four-context objective achieved lower mean accuracy than the full objective. Never compare their timing ratios as if one model improved the other.

Times include target preparation, forward passes, loss, gradients and updates. They exclude imports, data preparation, two warmup steps per implementation, scoring and the check suite. One CPU thread per numerical library, float64, alternating order with two dense-first pairs. These are six paired timings on a shared machine. They do not establish performance against optimized libraries, conventional cross-entropy, GPUs or large models. Both share the training loop. Separate scalar finite differences check the representation gradient, not the whole network.

## Finite arithmetic test

Mind activity 6846093 fixed the family in advance. Take the lines spanned by (1,s) with four distinct ordered slopes from the eight even integers from 0 to 14. Keep the four rows fixed. For each modulus use weight one precisely when the two generated submodules agree. This is a small observation problem, independent of the arithmetic theorem's hypotheses. The dense oracle explicitly enumerates submodule images. The folded method groups by normalized slope and restores the original row order for gradients. No field-rank shortcut is used at a composite modulus.

Of 1,680 ordered slope assignments all have the same mod-2 loss. Modulo 4 there are two different losses. In particular (0,2,4,6) and (0,4,2,6) agree at the coarse level and differ at the next one for the exact same rows. The observer that forgets which rows collided loses information even though the two refined partitions have the same block sizes. The formulas with a single global summary cannot recover the refined loss from these coarse observations. This finite counterexample diagnoses a specific loss of information, without establishing how to lift arbitrary data.

**Next test.** Learn which contexts to keep on a validation split. Freeze assignments before measuring a fresh task. Track time to the same validation accuracy against cross-entropy, a tuned pairwise implementation and the fully refined comparison. Reject the added mechanism if its context discovery costs more than it saves. For persistence use a fixed row registration across checkpoints and test predictions about when an earlier comparison becomes insufficient. In semantics or physics this is a proposed test design only. Neither domain was evaluated.

## Replay

Run from the experiments directory with NumPy and scikit-learn versions recorded in the JSON files.

    python paired_training.py
    python paired_masks.py
    python paired_lifts.py

The first two commands print new observations and fail on the frozen comparison gates. Timing will vary. The third reproduces the finite check. The verify-research checker reads paired_training.verify.json alongside the three saved JSON outputs. It validates observations and hashes independently of code execution.

## Source audit for the observer test

Partial editorial reading of GLn units 1, 2 and 3 in full and the indicated part of 5. This supplements the automatic queue independently. The graph uses the pinned version above.

- Unit 1, lines 1 to 3. The front page directs readers to Challenge.lean. Treat its list of mathematical goals as a navigation aid until dependencies have been checked.
- Unit 2, lines 7 to 36. The index includes a chosen ultrafilter and divergent scale. Moderate cardinality and negligible growth are upper bounds. An exact size also requires eventual positivity and convergence of log size divided by the scale.
- Unit 2, lines 38 to 50. The nearly filter uses exceptional sets of vanishing measure. Often instead asks for measurable sets with a positive uniform lower bound eventually. Frequency observed at a few finite levels certifies neither.
- Unit 2, lines 54 to 70. The adic interface requires a squarefree base greater than one, residue maps detecting divisibility, completeness and integer regularity. A prime-adic instance is provided. The finite residue experiment only uses a fragment.
- Unit 2, lines 75 to 91. Residue spaces quotient by powers of the base. Res.down returns zero outside descending levels, so a successful function call alone cannot certify a valid comparison.
- Unit 3, lines 10 to 30. Shear has an explicit inverse. Transport along an additive map here uses a compatible splitting with a zero fallback. The basic chart separates remainder and quotient at a selected power.
- Unit 3, lines 34 to 54. The fibre imposes monotonicity of reduced meet ranks and asymptotic factorization for evaluated formulas. The identity reduction uses exactness already supplied, leaving the construction of other reductions open.
- Unit 3, lines 56 to 82. Tameness is a clipping condition. Same tests normalized distances after reduction, with the index limit inside the scale limit. A state must also meet mean, shear and cancellation conditions. Matching the toy loss does not establish these.
- Unit 3, lines 84 to 102. Boxes impose an opposition equality. Boundedness quantifies over eligible levels, and a lattice separately requires scalar compatibility and descent. Fixed masks do not supply these obligations.
- Unit 3, lines 109 to 134. The generic fibre and the place-dependent scaled fibre are distinct. Height control permits an equivalent representative and low height quantifies over every size-zero rescaling. A single fitted scale is insufficient.
- Unit 5, lines 246 to 255. The normalized pairing criterion explicitly includes a mixed term. The distance calculation uses norm bounds and preserves the order of limits. This motivates testing alignment before using separate summaries.
