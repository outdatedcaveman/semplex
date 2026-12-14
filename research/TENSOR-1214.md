# A minimal shared linear representation of the frozen gate panel

The two preregistrations are [121401](../experiments/SPIKE_121401_REPORT.md) and [121402](../experiments/SPIKE_121402_REPORT.md). They use 192 five-bit completions and 6,986 nonconstant gate truth tables from 121304. No new fits. The compiler only receives the targets, gates and ticket counts. The old census is the test oracle.

## The tensor and its invariant

Index a slice by the target t and the operation o in {AND, OR}. Define A[t,o,i,j] = 1 when i ≠ j and applying o to gates i,j produces t, and 0 otherwise. The distinct-gate convention matches 121304. For positive integer ticket vector w, the frozen mass is

    M(t) = ½ Σ_o wᵀ A[t,o] w.

The half counts unordered pairs. Rows with identical nonempty neighborhoods form disjoint rectangles in each slice. Each rectangle contributes the product of two ticket sums. All counts follow by setting every ticket to one. Multiplying a slice on its left and right by invertible ticket diagonals preserves rank over Q. Over a finite field this argument requires nonzero residues.

Now keep the left gate visible and flatten the joint tensor into a matrix B with rows (t,o,i) and columns j. For arbitrary right weights v, the required observations are Bv. A shared linear encoding E of dimension d followed by linear decoding D must satisfy B = DE, so d ≥ rank(B). Even if the decoder is unrestricted, equal encoded values must imply equal observations. Hence ker(E) ⊆ ker(B) and the same bound holds. Conversely, select a row basis for E and record the combination coefficients in D. This attains the bound simultaneously for every v. Restricting the input to positive rational vectors still suffices for the kernel argument, since any rational vector is a difference of positive ones.

The quantity is unchanged by invertible changes of coordinates on either side of this flattening. For a common right basis change, all slices use the same right transformation. Independent right transformations per slice can change their joint span. An elementary example takes two identical one-row matrices [1,0]. Swapping the columns of just one raises the joint rank from one to two.

This is a finite implementation of the question about permitted transformations raised in the [December tensor reading](../charter/LITERATURE_REVIEW.md). The proof uses elementary linear algebra. It imports no arithmetic comparison theorem. It only controls a specified cut of the tensor. It gives no lower bound on general circuit size, storage in bytes or the cost of evaluating one fixed scalar.

## Results

| Measurement | Value |
|---|---:|
| Nonzero ordered entries | 44,334 |
| Nonempty equal-row groups | 2,979 |
| Sum of ranks of the 384 separate blocks | 2,772 |
| Joint rational rank | 2,124 |
| Right coordinates saved by sharing | 648 |
| Reduction relative to the direct sum | 23.38% |
| Reduction relative to all 6,986 gate coordinates | 69.60% |

All four 121401 criteria held. Its parity minors already give the full separate rational ranks on this panel. For 121402 the first verdict was NEITHER and the other two HELD. Positive ticket rescaling preserved the pivot structure. Every one of the 192 weighted masses was recovered from the common encoding. Preregistration used integer elimination language. The joint construction uses exact fractions of integers, checks each reconstructed row as a formal linear functional, and runs elimination modulo 1,000,003 independently. The independent verifier below uses integer-only elimination with primitive pivots.

The count is exact for every completion in this panel. In particular it spends none of the approximation budget in [the 121304 sensitivity test](MEASURE-1213.md#how-accurately-must-we-count). This is a representation theorem conditional on a supplied dictionary. It leaves open why training would select those multiplicities and whether a basis fitted to this panel spans new completions.

## Reproduce

From the Semplex root run `python -m experiments.verify_tensor1214` for the fast independent check. It evaluates feasible pairs directly, replays the odd minors, and uses exact integer elimination with short rows first and rare columns as pivots. It verifies the count and rank conclusions. To replay every construction and the coefficient-by-coefficient decoder test, run `python -m experiments.spike121401` and `python -m experiments.spike121402`. Both compare their serialized outputs with the frozen files. The full decoder construction is slower because it also retains and checks rational combinations.

The next test is prospective. Freeze a row basis on one set of targets, hold dictionary and dimension fixed, and measure rank growth and mass error on disjoint targets. The present panel establishes no out-of-sample advantage.
