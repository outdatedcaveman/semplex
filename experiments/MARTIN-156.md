# Which observer works for all inputs?

[Part I of Martin’s conjecture for Borel functions](https://hexagonmath.org/2612.09069)
by Keshav Srinivasan, 2612.09069v1, 26 December 2026.

**PARTIAL.** The 24 manuscript pages have 51 segment annotations.
The formal statements and two syntax tools were checked separately.
The full Lean development remains open. No theorem is promoted to
HAVE on this basis.

## Consequence for the shared witness program

The paper concerns Borel maps on reals preserving Turing equivalence.
It asserts that on a Turing cone the output degree is constant or the
output computes the input. Neither a single reduction index nor a
constant real output is the conclusion. The argument requires a Borel
lift. Unrestricted determinacy and a P0 derivation are outside its scope.

Sections 4 and 7 place the quantifiers in a useful order. Capture selects
one row order and one countable family of readings across a cone. Which
mark and index succeed can depend on the particular input. Only then
can exclusion choose a cone for that same family. A family fitted anew
on each input would evade the contradiction. In Synesism, require an
explicit list of what is fixed before seeing the instance and what the
local witness may supply. A cone, a conull set and a finite test sample
are three different domains.

## Applying section 4.4 in Semplex

Run `python -I experiments/martin156.py` in Semplex or
`python -I scripts/martin156.py` in Synesism. No dependencies.

**Positive control.** Eight states are equally probable. For a chosen
event B of size k, allocate each state 32 ± (8·1_B − k) of 256 seed
positions. This discretizes (4.4) at δ = 1/4. Sorting the positions
implements the two inverse CDFs with common random seeds. Blinding
the sign restores exactly 64 of 512 positions per state. Keeping the
sign gives an event-rate gap of 2k(8 − k)/256. All 254 nonconstant
events separated. The event is known in this test, so the perturbation
already names the feature of interest. A different readout can be blind
to it. The high bit shows zero contrast for a low-bit perturbation.

**Blind control.** Fix seven balanced parity partitions in advance
on the three input bits. Measure the difference in the number of
positive responses under each pair of opposite tilts. Dividing this
count difference by eight gives the corresponding unnormalized Walsh
coefficient. Add the ordinary positive count. The eight Walsh rows
are orthogonal with squared length eight. The transpose transform
recovers eight times the label vector. The calculation used every
one of the 256 Boolean rules. The pooled mean alone groups 70
balanced rules together. All seven contrasts distinguish every rule.
Omitting the last contrast leaves 255 signatures. Even and odd parity
of all three bits then agree on the other six contrasts and on the mean.

This is a finite Walsh transform with exact expectations. The use of
paired tilts tests what is lost by pooling. It does not identify a
unique physical mechanism or establish a learning speedup. Direct
labels for eight inputs suffice when those labels are available.
The intended use case is restricted access to aggregate responses.

**Next experiment.** Fix observer partitions on frozen representations
before seeing the task labels. Hold the admissible examples, labels
and backbone fixed across arms. Reweight the same observations in
opposite directions. Compare against the ordinary mean and equal-cost
random partitions on held-out tasks, with confidence intervals across
seeds. Reject the proposed benefit if the advantage disappears after
accounting for label cost, if a random partition matches it, or if
the same rule fails to transfer across tasks. Report the no-effect
control even if the main comparison succeeds.

## Artifact boundary

Pinned [Lean repository](https://github.com/Keshav-Srinivasan-mathematician/borel-martin/tree/e96c6f81c7e7b27581e6e3ede525282d0b00a5a9).
All 97 listed file digests matched. The two Python checkers were
read before running them in isolation against the archived formulas.
From a matching checkout, run `python -I -B tools/check_spec.py` and
`python -I -B tools/read_formulas.py`. All 16 named expansions matched
byte for byte. The Borel export contains 233,945 words. The second
check found closed formulas, checked the logical shapes, detected
synthetic padding and rejected seven malformed inputs. Literal subtree
tests cannot rule out a logically disguised assumption.

In sentences.fo, ConstantDegree and ComputesInput quantify their own
bases and use the correct reduction directions. CheckZFCBorel.lean
lines 23, 50 and 58 separate the game premises from their derivation
using Choice. Lines 68 and 76 use semantic consequence followed by
tableau completeness. These checks do not reproduce the derivations.
The next gate is isolated Lean 4.21.0 replay and inspection of dependencies
including the nonstandard-omega boundary and the internal game proof.
The ongoing HoTTTopos build belongs to a different source.

## Segment notes

The first number denotes the PDF page. The second selects the exact
hashed segment in the vault. The notes distinguish the claims of the
manuscript from the finite checks above.

reference:a94952ded603cb75269b15f338ca274abff90ff29e7fafee697680cd69613b60:cfc31bc2eca6fc222f1e096bd7e0a661cc57c2a22745ab363a7e8951468ac9d2

- 1.1 The asserted dichotomy is eventual on a Turing cone, for Borel maps respecting Turing equivalence. Section 9 must establish the specified derivability claim including choice and determinacy dependencies.
- 1.2 Theorem 1.1. Constancy is in output degree, with separate existential cone bases. Neither real-valued constancy nor uniform indices follow.
- 2.1 Steadiness in (1.1) permits a different exceptional null set at each base. Countable fibers, order preservation and uniform invariance are stronger prior regimes.
- 2.2 A positive-measure computation on a cylinder gives a majority algorithm. Marks combine relative randomness and minimality. Readings must have no access to the input base.
- 3.1 Capture removes the base oracle. Borel section measure, cofinality and countable joins permit one common subcone. Determinacy supplies the cone dichotomy.
- 3.2 A fixed continuous code can be absorbed into the base. The local game demands revelation of the index before seeing the next bit.
- 3.3 The strategy code records replies along finite histories. Recovery uses determinism of the preceding moves.
- 4.1 The game reduction uses the failure of eventual computation to fix an avoided real. Proposition 2.2 gives an atom. Finite-change symmetry and Fubini raise it to steadiness.
- 4.2 Lemma 2.3 requires commuting actions, compatible finite partitions and contraction for small bad sets. Correctness is promised at the two endpoints only.
- 5.1 The finite index approximation is fallible. Strict majority tolerates waiting branches. A uniform error bound per word alone cannot certify all words simultaneously.
- 5.2 Padding by identities preserves endpoints. Remove a shared endpoint exception before summing the remaining geometrically decreasing errors over a fixed enumeration.
- 6.1 Lemma 2.4. Initial flips eliminate low characters. The orientation and first surviving index separate shifted characters. The repeated average is far too large for a practical training algorithm.
- 6.2 Right multiplication with auxiliary randomness commutes with the tested left action. Centered fiber terms and the averaged component get contraction on different passes.
- 7.1 Chebyshev converts contraction to a small-set estimate. Conditional row addition uses a leading diagonal one to generate dense tail translations.
- 7.2 Correct bit guesses act identically. Only a wrong guess can give a discrepancy. The search never has to decide membership of the good set.
- 8.1 Two orientations give section constancy after fixing prefixes. Positive density in matched cylinders forces overlap and Fubini produces a single atom.
- 8.2 Universal tests, effective compactness and van Lambalgen transport randomness. The conull set must be fixed before selecting a high oracle.
- 9.1 Lemma 3.3 requires uniform control over the external parameter. Compact fibers make the test effectively open. Transfinite lexicographic minimization uses compactness at limits.
- 9.2 Marks have countably many partial Borel selectors. Passing to a higher base keeps their minimality but requires renewed relative randomness.
- 10.1 Lemma 3.6 freezes one least point over positive measure by projecting over a closed class of random parameters. Relative randomness of the witness then forces positive fiber measure.
- 10.2 Lemma 4.2 needs order preservation against arbitrary earlier competitors, quantitative measure domination and an atomless observable. Excluding dyadic ambiguities is essential.
- 11.1 Closed lifting preserves a least point. Once it is frozen, steadiness concentrates the proposed reading on a countable degree, contradicting atomlessness.
- 11.2 Conditional atoms come from rational quantiles on earlier rows. Replacing the map off the non-atomic locus must preserve all genuinely successful readings on a cone.
- 12.1 The successor case varies the last row monotonically. For a limit, square summability controls distortion while the divergent first-order sum drives separation.
- 12.2 Random cylinder coloring gives a small expected squared imbalance via collision probability. Approximate by clopen tests and center the signed density conditional on preceding rows.
- 13.1 The rowwise distribution functions telescope. Keep both dyadic names in the closed relation. An actual Borel output chooses a single name.
- 13.2 Inverse-density control yields a uniform lower bound on transported probabilities. Averaging signs restores the original law even though the same latent sample is reused.
- 14.1 The disagreement lower bound uses only marginals of the coupled indicators. Borel–Cantelli transfers infinitely many disagreements to distinct outputs.
- 14.2 Lemma 5.2. Positive information is finite evidence. Negative information needs one more row and an explicitly charged exceptional set.
- 15.1 Compactness stabilizes a least prefix. A first evidence stage excludes at most one fresh prefix conditional on the earlier rows.
- 15.2 The countable union costs one successor beyond the supremum. Codes are fixed on a common cone. The reduction may still depend on the mark index and error level.
- 15.3 Section 6 changes the object from a computation to a family of probability estimates that must be consistent with its own oracle.
- 16.1 Reports must be reliable everywhere on their open domains. A shifted rational threshold gives continuity for almost every auxiliary seed at each fixed point.
- 16.2 The closed name relation decodes uniquely. Regular seeds and steadiness imply almost sure degree agreement for fixed parameters by Fubini.
- 17.1 Finite query bounds give continuity after integrating seeds. A finite-dimensional fixed point and two compactness passages yield simultaneous martingale constraints.
- 17.2 Strictly exceeding seven eighths produces open reports. The basis lemma selects a solution name preserving randomness for this mark.
- 18.1 Countability fixes a representative and index on positive measure. Density strengthens this to a cylinder. Later the exceptional set of marks must be independent of the input.
- 18.2 Cylinder integrals and boundedness give weak continuity. Nearly orthogonal subsequences permit dyadic convex averages, not pointwise convergence of the original sequence.
- 19.1 Lemma 7.3 makes candidate outputs countable by rounding at finite nodes. First choose a distribution and only then a separation length for its support.
- 19.2 A second average targets the first separation length. Summable exceptions give a common conull set over the whole tree. Fresh sampling bits must be independent of the current history.
- 20.1 The affine score supermartingale works for both binary targets. The parent probability threshold forces both child means above seven eighths. Margins must survive rounding.
- 20.2 First separation identifies a child with the parent. The second identifies all good children with that child. Unbounded stable prefixes recover one entire answer.
- 21.1 Freezing the mark precedes fixing a representative on a positive-measure set. Capture chooses the order and reading family before exclusion chooses its cone.
- 21.2 Two cones intersect. The jump of a constant representative excludes simultaneous alternatives. The separate syntactic derivability claim needs its formal argument.
- 22.1 BorelClaim uses internal closure under computation operations and all sigma algebras. The programs comparison has an additional DC requirement.
- 22.2 Internal sequences may have externally nonstandard lengths. Separate the standard-omega comparison, the BD and DC factorization, and tableau completeness.
- 22.3 Existence of accepted finite scripts does not supply the expanded tableau. Do not advertise a concrete witness absent from the archive.
- 23.1 The file correspondence is at argument level. The formal cube and convergence proofs use different intermediate tools. Pin the release before replay.
- 23.2 Separate permitted Lean axioms from object-theoretic Choice. Formula syntax and expansion checks are weaker than kernel replay.
- 24.1 Bibliography separates the prior uniform and monotone regimes, the randomness basis and determinacy. The final Steifer citation concerns a different fiber restriction.
- 24.2 The disclosure covers AI assistance with proof, formalization and exposition. Treat independent replay as a separate evidential step.
